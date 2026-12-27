"""Check a workspace against folderflow's rules (FSD-006).

This tool runs all rules that a script can judge, including move-list.
It changes nothing.
"""

import json
import posixpath
import re
from bisect import bisect_right
from datetime import date
from typing import NamedTuple

from _common import (
    BRIEF,
    CODE,
    LINK,
    Finding,
    LinkChecker,
    Page,
    Report,
    Result,
    RunRecord,
    UnreadableError,
    Workspace,
    build_parser,
    choose_flow,
    compare_input,
    count,
    find_flows,
    find_links,
    find_name_problem,
    find_place,
    find_runs,
    fold,
    is_markdown,
    is_table_start,
    open_workspace,
    print_report,
    read_brief,
    read_checker,
    read_header,
    read_list,
    read_list_ranges,
    read_page,
    read_record,
    read_text,
    read_verdict,
    read_words,
    resolve_disk_path,
    run,
    split_blocks,
    split_cells,
    strip_outer_pipes,
    take_definitions,
    without_list_marks,
)

ENTRY_FILE = "AGENTS.md"
LISTING_FILE = "_listing.md"
FILE_BUDGET = 4_096
GAP_MARK = "Fill in:"

ADOPT_FOLDER = "_adopt"
MOVE_LIST_PATH = "_adopt/move-list.md"
LINKS_BEFORE_JSON = "_adopt/links-before.json"
LINKS_BEFORE_MD = "_adopt/links-before.md"

ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
HEADER_FIELD = re.compile(r"([^\W\d_][\w-]*):(?: +(.*))?")
WINDOWS_ABSOLUTE = re.compile(r"[A-Za-z]:|\\\\")

MEDIA_EXTENSIONS = frozenset(
    {
        # Video
        ".mp4",
        ".mov",
        ".m4v",
        ".mkv",
        ".avi",
        ".mxf",
        ".mts",
        ".m2ts",
        ".webm",
        ".braw",
        ".r3d",
        # Sound
        ".wav",
        ".aif",
        ".aiff",
        ".mp3",
        ".m4a",
        ".flac",
        ".ogg",
        # Pictures
        ".jpg",
        ".jpeg",
        ".png",
        ".heic",
        ".tif",
        ".tiff",
        ".gif",
        ".webp",
        ".svg",
        ".dng",
        ".cr2",
        ".cr3",
        ".nef",
        ".arw",
        ".raf",
        ".orf",
        ".rw2",
        ".xmp",
    }
)

PROJECT_EXTENSIONS = frozenset(
    {
        ".prproj",
        ".drp",
        ".fcpbundle",
        ".aep",
        ".kdenlive",
        ".osp",
        ".mlt",
        ".veg",
        ".als",
        ".logicx",
        ".flp",
        ".ptx",
        ".cpr",
        ".rpp",
        ".aup3",
        ".band",
        ".lrcat",
        ".cocatalog",
        ".psd",
        ".psb",
        ".ai",
        ".indd",
        ".xcf",
        ".kra",
        ".blend",
        ".afphoto",
        ".afdesign",
        ".afpub",
    }
)

MISSING_PART_MESSAGES = (
    ("Reads", 'nothing says what this stage reads. Add a "Reads" section with a list.'),
    ("Does", 'nothing says what this stage does. Add a "Does" section with a list.'),
    ("Writes", 'nothing says what this stage writes. Add a "Writes" section with a list.'),
    ("Gate", 'nothing says how this stage is checked. Add a "Gate" section with a list.'),
)


class MoveRow(NamedTuple):
    """One valid row from the Moves table in a move list."""

    line: int
    src: str
    dst: str
    is_folder: bool


class BeforeLink(NamedTuple):
    """One recorded link entry from links-before.json."""

    source: str
    line: int
    target: str
    leads_to: str | None
    section: str | None
    state: str


def _is_within(path: str, folder: str) -> bool:
    """Return whether path is folder itself or inside it."""
    if folder == ".":
        return True
    return path == folder or path.startswith(f"{folder}/")


def _is_in_adopt(path: str) -> bool:
    """Return whether path is _adopt itself or inside it."""
    cleaned = path.rstrip("/")
    return cleaned == ADOPT_FOLDER or cleaned.startswith(f"{ADOPT_FOLDER}/")


def _join_names(names: list[str]) -> str:
    """Format two or more names as a plain English list."""
    if len(names) == 2:
        return f"{names[0]} and {names[1]}"
    return f"{', '.join(names[:-1])} and {names[-1]}"


def _is_iso_date(value: str) -> bool:
    """Return whether value is a valid YYYY-MM-DD calendar date."""
    if not ISO_DATE.fullmatch(value):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def _find_header_field_line(text: str, header_length: int, name: str) -> int | None:
    """Return the 1-based line number of a top-level header field."""
    lines = text.split("\n")
    for number, line in enumerate(lines[1 : header_length - 1], start=2):
        if match := HEADER_FIELD.fullmatch(line.rstrip()):
            if match[1] == name:
                return number
    return None


def _check_unsafe_path(path: str, *, allow_dot: bool = False) -> str:
    """Return why a recorded path is unsafe, or empty text."""
    if not path:
        return "this path is empty."
    if "\0" in path:
        return "this path isn't valid."
    if path.startswith(("/", "\\")) or WINDOWS_ABSOLUTE.match(path):
        return "this path is absolute, not from the top of the workspace."
    if "\\" in path:
        return "this path uses a backslash. Use forward slashes."
    cleaned = path.rstrip("/")
    if not cleaned:
        return "this path is absolute, not from the top of the workspace."
    if cleaned == ".":
        return "" if allow_dot else "this path points to the whole workspace."
    parts = cleaned.split("/")
    if ".." in parts:
        return "this path leaves the workspace with `..`."
    return ""


def _extract_code_span(text: str, *, whole: bool) -> str | None:
    """Extract a Markdown code span from the start of text."""
    stripped = text.strip() if whole else text.lstrip()
    if not stripped.startswith("`"):
        return None
    fence_end = 0
    while fence_end < len(stripped) and stripped[fence_end] == "`":
        fence_end += 1
    fence = stripped[:fence_end]
    search = re.search(rf"(?<!`){re.escape(fence)}(?!`)", stripped[fence_end:])
    if not search:
        return None
    end = fence_end + search.start()
    if whole and stripped[end + fence_end :].strip():
        return None
    content = stripped[fence_end:end]
    if (
        len(content) >= 2
        and content.startswith(" ")
        and content.endswith(" ")
        and content.strip(" ")
    ):
        content = content[1:-1]
    return content


def _get_extension(name: str) -> str:
    """Return the lower-cased extension of a file or folder name."""
    base = posixpath.basename(name.rstrip("/"))
    _, ext = posixpath.splitext(base)
    return ext.lower()


def _find_move_row(
    path: str, file_rows: dict[str, MoveRow], folder_rows: list[MoveRow]
) -> MoveRow | None:
    """Return the most specific move row covering path, or None."""
    if path in file_rows:
        return file_rows[path]
    for row in folder_rows:
        if path.startswith(row.src):
            return row
    return None


def _apply_move(path: str, row: MoveRow) -> str:
    """Return where path ends up under row."""
    if not row.is_folder:
        return row.dst
    return row.dst + path[len(row.src) :]


def _find_wikilinks(page: Page) -> list[str]:
    """Return raw targets inside [[...]] outside code and comments."""
    found: list[str] = []
    for line in page.lines:
        if "[[" not in line:
            continue
        index = 0
        length = len(line)
        while index < length:
            ch = line[index]
            if ch == "\\":
                index += 2
                continue
            if ch == "`":
                start = index
                while index < length and line[index] == "`":
                    index += 1
                fence = line[start:index]
                close = re.search(rf"(?<!`){re.escape(fence)}(?!`)", line[index:])
                if close:
                    index += close.end()
                continue
            if ch == "[" and index + 1 < length and line[index + 1] == "[":
                end = line.find("]]", index + 2)
                if end != -1:
                    inner = line[index + 2 : end]
                    after = line[end + 2 : end + 3]
                    if inner and "[" not in inner and "]" not in inner and after not in ("(", "["):
                        found.append(inner)
                        index = end + 2
                        continue
            index += 1
    return found


def _normalize_wikilink_target(raw_inner: str) -> str:
    """Return the file part of [[target|alias]] or [[target#part]]."""
    # Table cells escape pipes as \|.
    target = re.split(r"\\?\|", raw_inner, maxsplit=1)[0]
    target = target.split("#", 1)[0].strip().lstrip("/")
    return target


def _find_moves_table(page: Page) -> tuple[bool, list[tuple[int, str]]]:
    """Locate the table under "## Moves".

    Returns (found_table, data_rows). Rows that an empty line cuts off
    count too: an app wouldn't show them, but someone wants them moved.
    """
    start = 0
    end = 0
    for heading in page.headings:
        if start and not end and heading.level <= 2:
            end = heading.line
        elif not start and heading.level == 2:
            name = read_words(heading.text).strip().lower()
            start = heading.line if name == "moves" else 0
    if not start:
        return False, []
    end = end or len(page.lines) + 1
    number = start + 1
    while number < end:
        line = page.lines[number - 1]
        below = page.lines[number] if number < end - 1 else ""
        if not line.strip():
            number += 1
            continue
        if is_table_start(line, below):
            below_table = enumerate(page.lines[number + 1 : end - 1], start=number + 2)
            rows = [
                (row_number, row)
                for row_number, row in below_table
                if row.lstrip().startswith("|") or "|" in row and "`" in row
            ]
            return True, rows
        number += 1
    return False, []


def _parent_folders(folded_path: str) -> list[str]:
    """Return every folded parent folder. The top level is ""."""
    parents = [""]
    parts = folded_path.rstrip("/").split("/")[:-1]
    current = ""
    for part in parts:
        current = f"{current}/{part}" if current else part
        parents.append(current)
    return parents


def _collect_project_folders(paths: list[str]) -> set[str]:
    """Return folded folders that directly hold an editing project."""
    project_folders: set[str] = set()
    for path in paths:
        parts = path.split("/")
        for index, part in enumerate(parts[:-1]):
            if _get_extension(part) in PROJECT_EXTENSIONS:
                owner = "/".join(parts[:index])
                project_folders.add(fold(owner) if owner else "")
                break
        if _get_extension(parts[-1]) in PROJECT_EXTENSIONS:
            owner = posixpath.dirname(path)
            project_folders.add(fold(owner) if owner else "")
    return project_folders


class MoveListChecker:
    """Checks a move list, before and after the moves (FSD-006.16)."""

    def __init__(self, workspace: Workspace) -> None:
        """Prepare state for checking a workspace's move list."""
        self._workspace = workspace
        # Moves concern every file, also the ones that other rules skip.
        self._everything = Workspace(str(workspace.root), templates=True, ignored=True)
        self._on_disk = {path for path in self._everything.files if not _is_in_adopt(path)}
        self._states: dict[str, str] = {}
        self.findings: list[Finding] = []
        self.finished = False
        self.has_moved = False

        self._has_json = False
        self._before_files: dict[str, int] = {}
        self._before_folders: set[str] = set()
        self._before_links: list[BeforeLink] = []
        self._rows: list[MoveRow] = []
        self._file_rows: dict[str, MoveRow] = {}
        self._folder_rows: list[MoveRow] = []
        self._rewritten: set[str] = set()
        self._protected_exts: set[str] = set()
        self._protected_files: set[str] = set()
        self._protected_folders: set[str] = set()
        self._taken: dict[str, str] = {}

    def _find_state(self, path: str) -> str:
        """Return what is at a place, such as "file" or "missing"."""
        if path not in self._states:
            self._states[path] = resolve_disk_path(self._workspace, path)[0]
        return self._states[path]

    def _is_file(self, path: str) -> bool:
        return self._find_state(path) == "file"

    def _is_dir(self, path: str) -> bool:
        return self._find_state(path) == "dir"

    def _exists(self, path: str) -> bool:
        return self._find_state(path) in ("file", "dir")

    def check(self) -> None:
        """Check the list, then what has moved already."""
        if not self._is_file(MOVE_LIST_PATH):
            message = "this isn't an ordinary file, so it wasn't opened."
            self.findings.append(Finding("read", MOVE_LIST_PATH, None, message))
            self.has_moved = True
            return
        try:
            text = self._workspace.read(MOVE_LIST_PATH)
        except UnreadableError as error:
            self.findings.append(Finding("read", MOVE_LIST_PATH, None, str(error)))
            self.has_moved = True
            return

        header = read_header(text)
        if "finished" in header.fields:
            finished_value = header.fields["finished"]
            if isinstance(finished_value, str) and _is_iso_date(finished_value):
                self.finished = True
                return
            line = _find_header_field_line(text, header.length, "finished")
            message = (
                "the value of `finished` isn't a date."
                " Write it as `YYYY-MM-DD`, for example `2027-01-04`."
            )
            self.findings.append(Finding("move-list", MOVE_LIST_PATH, line, message))

        for line, problem in header.problems:
            self.findings.append(Finding("header", MOVE_LIST_PATH, line, problem))

        approved = self._check_approved(header.fields)
        self._check_backup(header.fields)
        self._load_before_json()

        page = read_page(text)
        self._parse_moves(page)
        self._parse_rewritten(page)
        self._parse_protected_files(page, MOVE_LIST_PATH)
        self._load_entry_protected_files()

        self._check_rule_2_sources_existed()
        self._check_rule_3_protected()
        self._check_rule_4_wikilinks()
        self._check_rule_5_collisions()
        self._check_rule_6_windows_names()

        moved_by_row = self._find_moved_files()
        self.has_moved = bool(moved_by_row)
        if self.has_moved:
            if not approved:
                for row in self._rows:
                    if first := moved_by_row.get(row):
                        message = f"`{first}` has moved, but the list isn't approved."
                        self.findings.append(
                            Finding("move-list", MOVE_LIST_PATH, row.line, message)
                        )
            if self._has_json:
                self._taken = self._find_taken_places()
                self._check_after_rule_1_lost_files()
                self._check_after_rule_2_sizes()
                self._check_after_rule_3_links()
        else:
            self._workspace.notices.append(
                "nothing on the move list has moved yet, so only the rules"
                " move-list and collision ran"
            )

    def _check_approved(self, fields: dict[str, str | None]) -> bool:
        value = fields.get("approved")
        if value == "no":
            return False
        if isinstance(value, str) and value.startswith("yes, ") and _is_iso_date(value[5:]):
            return True
        message = (
            "it isn't clear whether this list is approved."
            " Write `approved: no`, or `approved: yes, ` and the date."
        )
        self.findings.append(Finding("move-list", MOVE_LIST_PATH, None, message))
        return False

    def _check_backup(self, fields: dict[str, str | None]) -> None:
        value = fields.get("backup")
        if not isinstance(value, str) or not value.strip():
            message = "no backup is named. Stop here until `backup:` says where it is."
            self.findings.append(Finding("move-list", MOVE_LIST_PATH, None, message))

    def _missing_json_finding(self) -> None:
        message = (
            "nothing says which files and links there were."
            " Make it with check_links.py and --graph."
        )
        self.findings.append(Finding("move-list", LINKS_BEFORE_JSON, None, message))

    def _load_before_json(self) -> None:
        state = self._find_state(LINKS_BEFORE_JSON)
        if state == "shortcut":
            message = "this file is a shortcut, so it wasn't opened."
            self.findings.append(Finding("move-list", LINKS_BEFORE_JSON, None, message))
            return
        if state == "missing":
            if self._is_file(LINKS_BEFORE_MD):
                self._workspace.notices.append(
                    "the links weren't compared, because they were recorded by hand"
                )
            else:
                self._missing_json_finding()
            return
        if state != "file":
            self._missing_json_finding()
            return
        try:
            raw = read_text(self._workspace.root / LINKS_BEFORE_JSON)
        except UnreadableError as error:
            self.findings.append(Finding("read", LINKS_BEFORE_JSON, None, str(error)))
            return
        try:
            data = json.loads(raw)
        except ValueError:
            self._missing_json_finding()
            return
        if (
            not isinstance(data, dict)
            or data.get("tool") != "check_links"
            or type(data.get("format")) is not int
            or data.get("format") != 1
        ):
            self._missing_json_finding()
            return
        raw_files = data.get("files")
        raw_links = data.get("links")
        if not isinstance(raw_files, list) or not isinstance(raw_links, list):
            self._missing_json_finding()
            return
        self._has_json = True
        for entry in raw_files:
            if not isinstance(entry, dict):
                self._findings_bad_json("this file list has an entry that isn't an object.")
                continue
            path = entry.get("path")
            size = entry.get("bytes")
            if not isinstance(path, str):
                self._findings_bad_json("a file entry is missing its path.")
                continue
            if problem := self._check_path_and_shortcut(path):
                self._findings_bad_json(f"`{path}`: {problem}")
                continue
            if type(size) is not int or size < 0:
                self._findings_bad_json(f"`{path}` has an invalid size.")
                continue
            self._before_files[path] = size
            parts = path.split("/")[:-1]
            folder = ""
            for part in parts:
                folder = f"{folder}/{part}" if folder else part
                self._before_folders.add(folder)
        for entry in raw_links:
            if not isinstance(entry, dict):
                self._findings_bad_json("this link list has an entry that isn't an object.")
                continue
            source = entry.get("from")
            line = entry.get("line")
            target = entry.get("target")
            leads_to = entry.get("leads_to")
            section = entry.get("section")
            link_state = entry.get("state")
            if (
                not isinstance(source, str)
                or type(line) is not int
                or line < 1
                or not isinstance(target, str)
                or not isinstance(link_state, str)
                or (leads_to is not None and not isinstance(leads_to, str))
                or (section is not None and not isinstance(section, str))
            ):
                self._findings_bad_json("a link entry is missing fields or has the wrong form.")
                continue
            if problem := self._check_path_and_shortcut(source):
                self._findings_bad_json(f"`{source}`: {problem}")
                continue
            if isinstance(leads_to, str) and leads_to:
                if problem := self._check_path_and_shortcut(leads_to, allow_dot=True):
                    self._findings_bad_json(f"`{leads_to}`: {problem}")
                    continue
            if link_state == "ok" and not leads_to:
                self._findings_bad_json(f"`{source}`: a working link has no target path.")
                continue
            self._before_links.append(
                BeforeLink(source, line, target, leads_to, section, link_state)
            )

    def _findings_bad_json(self, message: str) -> None:
        self.findings.append(Finding("move-list", LINKS_BEFORE_JSON, None, message))

    def _check_path_and_shortcut(self, path: str, *, allow_dot: bool = False) -> str:
        if problem := _check_unsafe_path(path, allow_dot=allow_dot):
            return problem
        state = self._find_state(path)
        if state == "shortcut":
            return "this path leads through a shortcut, so it wasn't opened."
        return ""

    def _parse_moves(self, page: Page) -> None:
        found_table, rows = _find_moves_table(page)
        if not found_table:
            message = 'nothing says what moves. Add a "Moves" section with a table.'
            self.findings.append(Finding("move-list", MOVE_LIST_PATH, None, message))
            return
        seen_sources: set[str] = set()
        for line_number, row_text in rows:
            cells = [cell.strip() for cell in split_cells(strip_outer_pipes(row_text))]
            if len(cells) < 2:
                message = "this row of the Moves table is broken. Use `| From | To |`."
                self.findings.append(Finding("move-list", MOVE_LIST_PATH, line_number, message))
                continue
            src = _extract_code_span(cells[0], whole=True)
            dst = _extract_code_span(cells[1], whole=True)
            if src is None or dst is None:
                message = "paths in the Moves table have to stand in `code`."
                self.findings.append(Finding("move-list", MOVE_LIST_PATH, line_number, message))
                continue
            src_problem = self._check_path_and_shortcut(src)
            dst_problem = self._check_path_and_shortcut(dst)
            if src_problem:
                message = f"`{src}`: {src_problem}"
                self.findings.append(Finding("move-list", MOVE_LIST_PATH, line_number, message))
            if dst_problem:
                message = f"`{dst}`: {dst_problem}"
                self.findings.append(Finding("move-list", MOVE_LIST_PATH, line_number, message))
            if src_problem or dst_problem:
                continue
            is_folder_src = src.endswith("/")
            is_folder_dst = dst.endswith("/")
            if is_folder_src != is_folder_dst:
                message = (
                    "one of these is a folder and the other isn't. A folder ends with a slash."
                )
                self.findings.append(Finding("move-list", MOVE_LIST_PATH, line_number, message))
                continue
            if src in seen_sources:
                message = f'`{src}` appears more than once in "Moves". Keep one row for it.'
                self.findings.append(Finding("move-list", MOVE_LIST_PATH, line_number, message))
                continue
            seen_sources.add(src)
            move_row = MoveRow(line_number, src, dst, is_folder_src)
            self._rows.append(move_row)
            if is_folder_src:
                self._folder_rows.append(move_row)
            else:
                self._file_rows[src] = move_row
        self._folder_rows.sort(key=lambda row: len(row.src), reverse=True)

    def _parse_rewritten(self, page: Page) -> None:
        for line_number, item in read_list(page, "Rewritten"):
            path = _extract_code_span(item, whole=False)
            if path is None:
                continue
            if problem := self._check_path_and_shortcut(path):
                message = f"`{path}`: {problem}"
                self.findings.append(Finding("move-list", MOVE_LIST_PATH, line_number, message))
                continue
            self._rewritten.add(path)

    def _parse_protected_files(self, page: Page, source_path: str) -> None:
        for line_number, item in read_list(page, "Protected files"):
            entry = _extract_code_span(item, whole=False)
            if entry is None or "*" in entry.removeprefix("*."):
                message = (
                    "this line protects nothing yet. Start it with a folder, an ending"
                    " such as `.pdf`, or the path to one file, in `code`."
                )
                self.findings.append(Finding("move-list", source_path, line_number, message))
                continue
            entry = entry.removeprefix("*") if entry.startswith("*.") else entry
            if entry.startswith(".") and "/" not in entry:
                self._protected_exts.add(entry.lower())
                # It can also be a file or folder, such as `.config`.
            if problem := self._check_path_and_shortcut(entry):
                message = f"`{entry}`: {problem}"
                self.findings.append(Finding("move-list", source_path, line_number, message))
                continue
            # The slash of a folder is easily forgotten.
            self._protected_folders.add(fold(entry.rstrip("/")))
            if not entry.endswith("/"):
                self._protected_files.add(fold(entry))

    def _load_entry_protected_files(self) -> None:
        if not self._is_file(ENTRY_FILE):
            return
        try:
            text = self._workspace.read(ENTRY_FILE)
        except UnreadableError:
            return
        self._parse_protected_files(read_page(text), ENTRY_FILE)

    def _check_rule_2_sources_existed(self) -> None:
        if not self._has_json:
            return
        for row in self._rows:
            if row.is_folder:
                exists = any(path.startswith(row.src) for path in self._before_files)
            else:
                exists = row.src in self._before_files
            if not exists:
                message = f"`{row.src}` wasn't there when the links were recorded."
                self.findings.append(Finding("move-list", MOVE_LIST_PATH, row.line, message))

    def _protected_reason(
        self, path: str, project_folders: set[str], *, is_folder: bool = False
    ) -> str:
        ext = _get_extension(path)
        if not is_folder and ext in MEDIA_EXTENSIONS:
            return "it's media"
        if ext in PROJECT_EXTENSIONS:
            return "it belongs to an editing project"
        folded = fold(path.rstrip("/"))
        parts = folded.split("/")
        for part in parts[:-1]:
            if _get_extension(part) in PROJECT_EXTENSIONS:
                return "it belongs to an editing project"
        parents = _parent_folders(folded)
        for parent in parents:
            if parent in project_folders:
                return "it belongs to an editing project"
        if is_folder and folded in project_folders:
            return "it belongs to an editing project"
        # An ending can have two dots, or be a whole name: `.env`.
        if not is_folder and path.lower().endswith(tuple(self._protected_exts)):
            return "it's on the list of protected files"
        if not is_folder and folded in self._protected_files:
            return "it's on the list of protected files"
        for parent in parents:
            if parent and parent in self._protected_folders:
                return "it's on the list of protected files"
        if is_folder and folded in self._protected_folders:
            return "it's on the list of protected files"
        return ""

    def _check_rule_3_protected(self) -> None:
        # A file that nobody recorded is still somebody's file.
        all_files = sorted(self._on_disk.union(self._before_files))
        project_folders = _collect_project_folders(all_files)
        by_row: dict[MoveRow, list[str]] = {}
        for path in all_files:
            matched = _find_move_row(path, self._file_rows, self._folder_rows)
            if matched is not None:
                by_row.setdefault(matched, []).append(path)
        for row in self._rows:
            if row.is_folder:
                covered = by_row.get(row, [])
                reported = False
                for path in covered:
                    if reason := self._protected_reason(path, project_folders):
                        message = f"`{path}` is protected: {reason}. It has to stay where it is."
                        self.findings.append(
                            Finding("move-list", MOVE_LIST_PATH, row.line, message)
                        )
                        reported = True
                if not reported:
                    if reason := self._protected_reason(row.src, project_folders, is_folder=True):
                        message = (
                            f"`{row.src}` is protected: {reason}. It has to stay where it is."
                        )
                        self.findings.append(
                            Finding("move-list", MOVE_LIST_PATH, row.line, message)
                        )
            elif reason := self._protected_reason(row.src, project_folders):
                message = f"`{row.src}` is protected: {reason}. It has to stay where it is."
                self.findings.append(Finding("move-list", MOVE_LIST_PATH, row.line, message))

    def _check_rule_4_wikilinks(self) -> None:
        all_files = sorted(self._before_files) if self._has_json else sorted(self._on_disk)
        renamed: list[tuple[str, MoveRow]] = []
        for path in all_files:
            if _is_in_adopt(path):
                continue
            row = _find_move_row(path, self._file_rows, self._folder_rows)
            if row is None:
                continue
            new_path = _apply_move(path, row)
            if posixpath.basename(path) != posixpath.basename(new_path):
                renamed.append((path, row))
        if not renamed:
            return
        by_name: dict[str, list[tuple[str, str]]] = {}
        by_path: list[tuple[str, str, str]] = []
        md_files = [path for path in sorted(self._on_disk) if is_markdown(path)]
        for source_md in md_files:
            try:
                text = self._workspace.read(source_md)
            except UnreadableError:
                continue
            page = read_page(text)
            for raw_inner in _find_wikilinks(page):
                target_part = _normalize_wikilink_target(raw_inner)
                if not target_part:
                    continue
                folded_target = fold(target_part)
                if "/" in folded_target:
                    by_path.append((folded_target, source_md, raw_inner))
                else:
                    by_name.setdefault(folded_target, []).append((source_md, raw_inner))
        for old_path, row in renamed:
            base = posixpath.basename(old_path)
            stem = base[:-3] if is_markdown(old_path) else posixpath.splitext(base)[0]
            folded_base = fold(base)
            folded_stem = fold(stem)
            folded_path = fold(old_path)
            path_no_ext = (
                old_path[:-3] if is_markdown(old_path) else posixpath.splitext(old_path)[0]
            )
            folded_path_no_ext = fold(path_no_ext)
            hit: tuple[str, str] | None = None
            for key in (folded_stem, folded_base):
                if matches := by_name.get(key):
                    hit = matches[0]
                    break
            if hit is None:
                for folded_target, source_md, raw_inner in by_path:
                    if (
                        folded_path == folded_target
                        or folded_path.endswith(f"/{folded_target}")
                        or folded_path_no_ext == folded_target
                        or folded_path_no_ext.endswith(f"/{folded_target}")
                    ):
                        hit = (source_md, raw_inner)
                        break
            if hit is not None:
                source_md, raw_inner = hit
                message = (
                    f"`{old_path}` can't get a new name:"
                    f" {source_md} finds it with [[{raw_inner}]]."
                )
                self.findings.append(Finding("move-list", MOVE_LIST_PATH, row.line, message))

    def _check_rule_5_collisions(self) -> None:
        all_files = (
            [path for path in sorted(self._before_files) if not _is_in_adopt(path)]
            if self._has_json
            else sorted(self._on_disk)
        )
        seen: dict[str, tuple[str, str, MoveRow | None]] = {}
        for old_path in all_files:
            row = _find_move_row(old_path, self._file_rows, self._folder_rows)
            new_path = _apply_move(old_path, row) if row else old_path
            key = fold(new_path)
            if key in seen:
                first_old, first_new, first_row = seen[key]
                chosen = row or first_row
                if chosen is None:
                    continue
                target_name = first_new if row is None else new_path
                message = f"`{first_old}` and `{old_path}` would both end up as `{target_name}`."
                self.findings.append(Finding("move-list", MOVE_LIST_PATH, chosen.line, message))
            else:
                seen[key] = (old_path, new_path, row)

    def _check_rule_6_windows_names(self) -> None:
        for row in self._rows:
            cleaned = row.dst.removesuffix("/") if row.is_folder else row.dst
            parts = cleaned.split("/")
            if any(fold(part) == ".git" for part in parts):
                message = (
                    f"`{row.dst}` is inside `.git`, which belongs to git. Pick another place."
                )
                self.findings.append(Finding("move-list", MOVE_LIST_PATH, row.line, message))
                continue
            if fold(parts[0]) == ADOPT_FOLDER:
                message = (
                    f"`{row.dst}` is inside `_adopt/`, which is only for adopting this folder."
                    " Pick another place."
                )
                self.findings.append(Finding("move-list", MOVE_LIST_PATH, row.line, message))
                continue
            for part in parts:
                if problem := find_name_problem(part):
                    reason = problem.split(". ", 1)[0]
                    message = (
                        f"`{row.dst}` won't work on Windows ({part}): {reason}."
                        " Rename it so it works on Windows."
                    )
                    self.findings.append(Finding("move-list", MOVE_LIST_PATH, row.line, message))
                    break

    def _find_moved_files(self) -> dict[MoveRow, str]:
        moved: dict[MoveRow, str] = {}
        if not self._has_json:
            for row in self._rows:
                if not self._exists(row.src) and self._exists(row.dst):
                    moved[row] = row.src
            return moved
        for path in sorted(self._before_files):
            row = _find_move_row(path, self._file_rows, self._folder_rows)
            if row is not None and row not in moved and self._has_left(path, row):
                moved[row] = path
        return moved

    def _has_left(self, path: str, row: MoveRow) -> bool:
        """Return whether a file has moved, or was copied already."""
        new_path = _apply_move(path, row)
        if fold(path) == fold(new_path):
            # On Windows and most Macs, both names open the same file.
            return path != new_path and new_path in self._on_disk
        return not self._exists(path) or (
            new_path not in self._before_files and self._exists(new_path)
        )

    def _find_taken_places(self) -> dict[str, str]:
        """Return the old places that another file moves to."""
        taken: dict[str, str] = {}
        for path in self._before_files:
            row = _find_move_row(path, self._file_rows, self._folder_rows)
            if row is not None and (place := _apply_move(path, row)) != path:
                taken[place] = path
        return taken

    def _check_after_rule_1_lost_files(self) -> None:
        for old_path in sorted(self._before_files):
            if _is_in_adopt(old_path):
                continue
            row = _find_move_row(old_path, self._file_rows, self._folder_rows)
            new_path = _apply_move(old_path, row) if row else old_path
            mover = self._taken.get(old_path)
            # What's at the old place may be another file by now.
            is_replaced = mover is not None and not self._is_file(mover)
            is_old_there = self._is_file(old_path) and (new_path == old_path or not is_replaced)
            if not is_old_there and not self._is_file(new_path):
                message = "this file is gone: it isn't at its old place or at its new one."
                self.findings.append(Finding("move-list", old_path, None, message))

    def _check_after_rule_2_sizes(self) -> None:
        for old_path, old_bytes in sorted(self._before_files.items()):
            if _is_in_adopt(old_path) or is_markdown(old_path):
                continue
            row = _find_move_row(old_path, self._file_rows, self._folder_rows)
            new_path = _apply_move(old_path, row) if row else old_path
            current = new_path if self._is_file(new_path) else old_path
            if not self._is_file(current):
                continue
            try:
                size = (self._workspace.root / current).lstat().st_size
            except OSError as error:
                message = f"this file can't be opened: {error.strerror}."
                self.findings.append(Finding("read", current, None, message))
                continue
            if size != old_bytes:
                message = (
                    f"this file was {old_bytes:,} bytes before the moves,"
                    f" and now it's {size:,}. Compare it with the backup."
                )
                self.findings.append(Finding("move-list", current, None, message))

    def _check_after_rule_3_links(self) -> None:
        before_by_file: dict[str, list[BeforeLink]] = {}
        for link in self._before_links:
            if _is_in_adopt(link.source):
                continue
            before_by_file.setdefault(link.source, []).append(link)
        if not before_by_file:
            return
        link_checker = LinkChecker(self._everything)
        now_results = link_checker.check_links()
        unreadable_findings = {
            finding.path: finding for finding in link_checker.findings if finding.rule == "read"
        }
        now_by_file: dict[str, list[Result]] = {}
        for result in now_results:
            now_by_file.setdefault(result.page, []).append(result)
        for old_from, old_list in sorted(before_by_file.items()):
            row = _find_move_row(old_from, self._file_rows, self._folder_rows)
            new_from = _apply_move(old_from, row) if row else old_from
            if old_from in self._rewritten or new_from in self._rewritten:
                continue
            if self._is_file(new_from):
                current_from = new_from
            elif self._is_file(old_from):
                current_from = old_from
            else:
                continue
            if current_from in unreadable_findings:
                self.findings.append(unreadable_findings[current_from])
                continue
            now_list = now_by_file.get(current_from, [])
            if len(old_list) != len(now_list):
                message = (
                    f"this file had {count(len(old_list), 'link')} before the moves,"
                    f" and now it has {len(now_list)}. Compare it with the backup."
                )
                self.findings.append(Finding("move-list", current_from, None, message))
                continue
            for old_link, now_link in zip(old_list, now_list, strict=True):
                if old_link.state != "ok" or not old_link.leads_to:
                    continue
                self._compare_one_link(current_from, old_link, now_link)

    def _compare_one_link(self, current_from: str, old_link: BeforeLink, now_link: Result) -> None:
        old_target = old_link.leads_to.rstrip("/") or "."
        is_file_target = old_target in self._before_files
        if is_file_target:
            target_row = _find_move_row(old_target, self._file_rows, self._folder_rows)
            expected = _apply_move(old_target, target_row) if target_row else old_target
            allowed = {expected}
            if old_target not in self._taken and self._is_file(old_target):
                allowed.add(old_target)
        elif old_target == ".":
            expected = "."
            allowed = {"."}
        else:
            folder_row = _find_move_row(f"{old_target}/", {}, self._folder_rows)
            if folder_row is not None:
                expected = _apply_move(f"{old_target}/", folder_row).rstrip("/") or "."
                allowed = {expected}
                is_taken = any(row.dst.rstrip("/") == old_target for row in self._folder_rows)
                if not is_taken and self._is_dir(old_target):
                    allowed.add(old_target)
            else:
                if not self._is_dir(old_target):
                    return
                expected = old_target
                allowed = {old_target}
        if now_link.state == "ok" and now_link.leads_to is not None:
            actual = now_link.leads_to.rstrip("/") or "."
            if actual in allowed:
                return
            ending = f"It leads to {actual}."
        else:
            ending = "It leads nowhere."
        message = f"this link led to {old_target}, so it should lead to {expected} now. {ending}"
        self.findings.append(Finding("move-list", current_from, now_link.link.line, message))


def _is_router(path: str, page: Page, linked_lines: list[int]) -> bool:
    """Return whether a Markdown file counts as a router."""
    if path == ENTRY_FILE or posixpath.basename(path) == LISTING_FILE:
        return True
    heading_lines = {heading.line for heading in page.headings}
    pieces: list[tuple[int, int]] = []
    seen_rows: set[int] = set()
    targets: dict[str, str] = {}
    for block in split_blocks(page.lines):
        block = take_definitions(block, targets)
        if not block.text.strip():
            continue
        if block.line in heading_lines or block.kind in ("heading", "table-head", "table-rule"):
            continue
        if block.kind == "table-row":
            if block.line not in seen_rows:
                seen_rows.add(block.line)
                pieces.append((block.line, block.line))
        elif block.is_paragraph:
            end = block.line + block.text.count("\n")
            pieces.append((block.line, end))
    if len(pieces) < 2:
        return False
    for start, end in pieces:
        index = bisect_right(linked_lines, end) - 1
        if index < 0 or linked_lines[index] < start:
            return False
    return True


def _is_too_wide(scope: str, flow: str, flow_stages: list[str]) -> bool:
    """Return whether a write scope is too wide for a stage."""
    if scope == ".":
        return True
    if _is_within(scope, "runs") or _is_within("runs", scope):
        return True
    if flow:
        return _is_within(scope, flow) or _is_within(flow, scope)
    return any(_is_within(scope, stage) or _is_within(stage, scope) for stage in flow_stages)


def _check_collisions(workspace: Workspace) -> list[Finding]:
    """Check for names that Windows or most Macs can't tell apart."""
    by_parent: dict[str, set[str]] = {}
    for path in (*workspace.files, *workspace.folders, *(s.path for s in workspace.skipped)):
        if path == ".":
            continue
        parent, name = posixpath.split(path)
        by_parent.setdefault(parent, set()).add(name)
    findings: list[Finding] = []
    for parent in sorted(by_parent):
        seen: dict[str, str] = {}
        for name in sorted(by_parent[parent]):
            key = fold(name)
            if key in seen:
                first = seen[key]
                full = posixpath.join(parent, name)
                message = (
                    f"Windows and most Macs can't keep this next to {first}:"
                    " only capitals or accents tell them apart. Rename one."
                )
                findings.append(Finding("collision", full, None, message))
            else:
                seen[key] = name
    return findings


class WorkspaceChecker:
    """Runs all workspace rules."""

    def __init__(self, workspace: Workspace, *, skip_missing_entry: bool = False) -> None:
        """Prepare state for checking one workspace."""
        self._workspace = workspace
        self._files = set(workspace.files)
        self._flows = find_flows(workspace)
        self._skip_missing_entry = skip_missing_entry
        self.findings: list[Finding] = []
        self.stage_count = sum(len(stages) for stages in self._flows.values())
        self.run_count = 0

        self._brief_paths = {
            posixpath.join(flow, stage, BRIEF)
            for flow, stages in self._flows.items()
            for stage in stages
        }
        self._brief_pages: dict[str, Page] = {}
        self._entry_lines: set[str] | None = None
        self._routers: set[str] = set()
        self._router_links: dict[str, dict[str, int]] = {}

    def run_all(self) -> None:
        """Run every check against the workspace."""
        only_moving = False
        # Looked up on the disk, because git may ignore `_adopt/`.
        if resolve_disk_path(self._workspace, MOVE_LIST_PATH)[0] != "missing":
            move_checker = MoveListChecker(self._workspace)
            move_checker.check()
            self.findings.extend(move_checker.findings)
            only_moving = not move_checker.finished and not move_checker.has_moved
        if not only_moving:
            self._check_entry_presence()
            self._scan_markdown()
            self._check_sizes()
            self._check_depth()
            self._check_flows_and_briefs()
            self._check_runs()
        self.findings.extend(_check_collisions(self._workspace))

    def _read_text(self, path: str) -> str | None:
        try:
            return self._workspace.read(path)
        except UnreadableError as error:
            self.findings.append(Finding("read", path, None, str(error)))
            return None

    def _target_exists(self, place: str) -> bool:
        target = place.rstrip("/")
        if not target or target == ".":
            return False
        found = self._workspace.locate(target)
        if found.state != "ok":
            return False
        if place.endswith("/"):
            return (self._workspace.root / found.path).is_dir()
        return True

    def _check_entry_presence(self) -> None:
        if ENTRY_FILE not in self._files:
            if not self._skip_missing_entry:
                message = (
                    "there is no entry file. Every workspace starts with an AGENTS.md at the top."
                )
                self.findings.append(Finding("entry", ENTRY_FILE, None, message))
            return
        text = self._read_text(ENTRY_FILE)
        if text is None:
            return
        self._entry_lines = {line.strip() for line in text.split("\n") if line.strip()}
        page = read_page(text)
        has_link = False
        for link in page.links:
            place = find_place(ENTRY_FILE, link)
            if not place or place.rstrip("/") == ENTRY_FILE:
                continue
            if self._target_exists(place):
                has_link = True
                break
        if not has_link:
            message = 'this file doesn\'t lead anywhere. Add a "Where to go" section with links.'
            self.findings.append(Finding("entry", ENTRY_FILE, None, message))
        self._record_router(ENTRY_FILE, page)

    def _record_router(self, path: str, page: Page) -> None:
        first_links: dict[str, int] = {}
        linked_lines: set[int] = set()
        for link in page.links:
            place = find_place(path, link)
            if not place:
                continue
            target = place.rstrip("/")
            if not target or target == ".":
                continue
            if link.target.partition("#")[0].partition("?")[0]:
                linked_lines.add(link.line)
            if not place.endswith("/") and target != path and target != ENTRY_FILE:
                if target not in first_links or link.line < first_links[target]:
                    first_links[target] = link.line
        if path.startswith("runs/"):
            return
        if _is_router(path, page, sorted(linked_lines)):
            self._routers.add(path)
            self._router_links[path] = first_links

    def _scan_markdown(self) -> None:
        entry_lines = self._entry_lines
        half_check = bool(entry_lines)
        for path in self._workspace.markdown:
            if path == ENTRY_FILE:
                continue
            text = self._read_text(path)
            if text is None:
                continue
            if half_check and entry_lines is not None:
                other_lines = {line.strip() for line in text.split("\n") if line.strip()}
                if len(entry_lines & other_lines) * 2 > len(entry_lines):
                    message = (
                        "this looks like a copy of AGENTS.md."
                        " Replace its text with one line: @AGENTS.md"
                    )
                    self.findings.append(Finding("entry", path, None, message))
            page = read_page(text)
            if path in self._brief_paths:
                self._brief_pages[path] = page
            self._record_router(path, page)
            if not path.startswith("runs/"):
                self._check_gaps(path, page)

    def _check_gaps(self, path: str, page: Page) -> None:
        for line_number, line in enumerate(page.lines, start=1):
            stripped = without_list_marks(line).lstrip()
            if not stripped.startswith(GAP_MARK):
                continue
            rest = stripped.removeprefix(GAP_MARK).strip().removesuffix(".").rstrip()
            if rest:
                message = f"this gap isn't filled in yet: {rest}."
            else:
                message = "this gap isn't filled in yet."
            self.findings.append(Finding("gap", path, line_number, message))

    def _check_sizes(self) -> None:
        paths = sorted({path for path in (ENTRY_FILE, *self._brief_paths) if path in self._files})
        for path in paths:
            try:
                size = (self._workspace.root / path).lstat().st_size
            except OSError as error:
                message = f"this file can't be opened: {error.strerror}."
                self.findings.append(Finding("read", path, None, message))
                continue
            if size > FILE_BUDGET:
                message = (
                    f"this file is {size:,} bytes, and the limit is {FILE_BUDGET:,}."
                    " Move details into a file it links to."
                )
                self.findings.append(Finding("size", path, None, message))

    def _check_depth(self) -> None:
        for source in sorted(self._routers):
            for target, line in self._router_links[source].items():
                if target not in self._routers:
                    continue
                if target == ENTRY_FILE or target == source:
                    continue
                if source == ENTRY_FILE and posixpath.basename(target) == LISTING_FILE:
                    continue
                if source == ENTRY_FILE:
                    message = (
                        f"{target} only leads to other files."
                        " Link to those files from here instead."
                    )
                else:
                    message = (
                        f"this file only leads to other files, and so does {target}."
                        f" Link to {target} from AGENTS.md instead."
                    )
                self.findings.append(Finding("depth", source, line, message))

    def _check_flows_and_briefs(self) -> None:
        for flow, stages in self._flows.items():
            by_number: dict[str, list[str]] = {}
            for stage in stages:
                by_number.setdefault(stage[:2], []).append(stage)
            for number in sorted(by_number):
                sharing = by_number[number]
                if len(sharing) > 1:
                    joined = _join_names(sharing)
                    message = f"{joined} have the same number, so their order isn't clear."
                    self.findings.append(Finding("brief", flow or ".", None, message))
            for stage in stages:
                self._check_stage_brief(flow, stages, stage)

    def _check_stage_brief(self, flow: str, flow_stages: list[str], stage: str) -> None:
        stage_dir = posixpath.join(flow, stage)
        brief_path = posixpath.join(stage_dir, BRIEF)
        if brief_path not in self._files:
            message = "this stage has no brief. Add a BRIEF.md."
            self.findings.append(Finding("brief", stage_dir, None, message))
            return
        page = self._brief_pages.get(brief_path)
        if page is None:
            return
        for title, message in MISSING_PART_MESSAGES:
            if not read_list(page, title):
                self.findings.append(Finding("brief", brief_path, None, message))
        self._check_brief_lines(brief_path, page)
        self._check_gate(brief_path, page)
        self._check_write_scope(flow, flow_stages, stage, brief_path, page)

    def _check_brief_lines(self, brief_path: str, page: Page) -> None:
        for title in ("Reads", "Writes"):
            for start, end, text in read_list_ranges(page, title):
                has_link = any(
                    start <= link.line <= end and find_place(brief_path, link)
                    for link in page.links
                )
                has_code = any("/" in code[2] for code in CODE.finditer(LINK.sub("", text)))
                if not has_link and not has_code:
                    message = (
                        "this line names no file or folder."
                        " Add a link, or a path in `code` with a slash in it."
                    )
                    self.findings.append(Finding("brief", brief_path, start, message))

    def _check_gate(self, brief_path: str, page: Page) -> None:
        gate_items = read_list(page, "Gate")
        if not gate_items:
            return
        if not read_checker(page):
            message = (
                "the gate doesn't say who checks."
                " Start its list with `Checker: person`, `Checker: script` or `Checker: model`."
            )
            self.findings.append(Finding("brief", brief_path, None, message))
        elif len(gate_items) < 2:
            message = "the gate doesn't say what has to be true. Add a line below the checker."
            self.findings.append(Finding("brief", brief_path, None, message))

    def _check_write_scope(
        self, flow: str, flow_stages: list[str], stage: str, brief_path: str, page: Page
    ) -> None:
        allowed_scopes: list[str] = []
        wide_scopes: list[str] = []
        for link in find_links(page, "Write scope"):
            place = find_place(brief_path, link)
            if not place:
                continue
            scope = place.rstrip("/")
            if _is_too_wide(scope, flow, flow_stages):
                message = (
                    f"`{link.target}` is too wide: a stage never writes to the whole workspace,"
                    " to other runs or to its own instructions."
                )
                self.findings.append(Finding("write-scope", brief_path, link.line, message))
                wide_scopes.append(scope)
            else:
                allowed_scopes.append(scope)

        brief = read_brief(page)
        for line, code_path in brief.writes:
            normalized = posixpath.normpath(code_path)
            if normalized != stage and not normalized.startswith(f"{stage}/"):
                message = (
                    f"`{code_path}` isn't in this brief's \"Write scope\"."
                    f" Add it there, or write to `{stage}/`."
                )
                self.findings.append(Finding("write-scope", brief_path, line, message))

        for link in find_links(page, "Writes"):
            place = find_place(brief_path, link)
            if not place:
                continue
            target = place.rstrip("/")
            if not any(_is_within(target, scope) for scope in allowed_scopes) and not any(
                _is_within(target, scope) for scope in wide_scopes
            ):
                message = (
                    f"`{link.target}` isn't in this brief's \"Write scope\"."
                    f" Add it there, or write to `{stage}/`."
                )
                self.findings.append(Finding("write-scope", brief_path, link.line, message))

    def _check_runs(self) -> None:
        runs = find_runs(self._workspace)
        self.run_count = len(runs.begun)
        for run_folder in runs.begun:
            self._check_one_run(run_folder, runs.stages[run_folder], runs.with_files)

    def _read_run_record(self, run_folder: str) -> RunRecord | None:
        record_path = f"{run_folder}/run.md"
        if record_path not in self._files:
            return None
        text = self._read_text(record_path)
        if text is None:
            return None
        return read_record(text, record_path)

    def _check_one_run(
        self, run_folder: str, run_stages: list[str], with_files: set[tuple[str, str]]
    ) -> None:
        record = self._read_run_record(run_folder)
        flow, _ = choose_flow(record, self._flows)
        states: dict[str, str] = {}
        for stage in run_stages:
            verdict_path = f"{run_folder}/{stage}/verdict.md"
            if verdict_path not in self._files:
                states[stage] = "none"
                continue
            text = self._read_text(verdict_path)
            if text is None:
                states[stage] = "unclear"
                continue
            verdict = read_verdict(text)
            if verdict.state == "pass":
                states[stage] = "passed"
            elif verdict.state == "fail":
                states[stage] = "failed"
            else:
                states[stage] = "unclear"
                message = (
                    "the first line has to be `pass` or `fail: ` and the reason, and nothing else."
                )
                self.findings.append(Finding("verdict", verdict_path, 1, message))

        ordered = self._flows[flow] if flow is not None else run_stages
        for index, stage in enumerate(ordered):
            state = states.get(stage, "none")
            if state == "passed":
                continue
            later = next(
                (name for name in ordered[index + 1 :] if (run_folder, name) in with_files),
                None,
            )
            if later is None:
                continue
            if state == "failed":
                path = f"{run_folder}/{stage}/verdict.md"
                message = f"{later} has begun, but {stage} failed its gate."
            elif state == "unclear":
                path = f"{run_folder}/{stage}/verdict.md"
                message = f"{later} has begun, but {stage} hasn't passed its gate."
            else:
                path = f"{run_folder}/{stage}"
                message = f"{later} has begun, but {stage} has no verdict."
            self.findings.append(Finding("verdict", path, None, message))

        if flow is not None and record is not None:
            self._check_passed_outputs(run_folder, flow, record, states)

    def _check_passed_outputs(
        self, run_folder: str, flow: str, record: RunRecord, states: dict[str, str]
    ) -> None:
        for stage in self._flows[flow]:
            if states.get(stage) != "passed":
                continue
            brief_path = posixpath.join(flow, stage, BRIEF)
            page = self._brief_pages.get(brief_path)
            if page is None:
                continue
            still_same = any(
                item.path == brief_path
                and compare_input(self._workspace, brief_path, item.recorded) == "same"
                for item in record.inputs
            )
            if not still_same:
                continue
            seen: set[str] = set()
            for _, written_path in read_brief(page).writes:
                if written_path in seen:
                    continue
                seen.add(written_path)
                if not self._output_exists(run_folder, written_path):
                    verdict_path = f"{run_folder}/{stage}/verdict.md"
                    message = f"this stage passed, but {written_path} isn't there."
                    self.findings.append(Finding("verdict", verdict_path, None, message))

    def _output_exists(self, run_folder: str, written_path: str) -> bool:
        normalized = posixpath.normpath(written_path)
        if written_path.startswith("/") or normalized == ".." or normalized.startswith("../"):
            return False
        target = f"{run_folder}/{normalized}"
        state, _ = resolve_disk_path(self._workspace, target)
        return state == "dir" if written_path.endswith("/") else state == "file"


def main(argv: list[str] | None = None) -> int:
    """Check one workspace, and print the report."""
    parser = build_parser("check", "Check a workspace against folderflow's rules.")
    arguments = parser.parse_args(argv)
    workspace = open_workspace(parser, arguments)
    workspace.skip_inner_workspaces()

    skip_missing_entry = not workspace.files and arguments.allow_empty
    checker = WorkspaceChecker(workspace, skip_missing_entry=skip_missing_entry)
    checker.run_all()
    report = Report(
        tool="check",
        checked={
            "file": len(workspace.files),
            "stage": checker.stage_count,
            "run": checker.run_count,
        },
        findings=checker.findings,
        empty="" if workspace.files else "no files",
        notes=[],
        more={},
    )
    return print_report(report, workspace, arguments)


if __name__ == "__main__":
    run(main)
