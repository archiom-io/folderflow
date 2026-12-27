"""Check a workspace against folderflow's rules (FSD-006).

This tool runs the rules that a script can judge, except move-list. It
changes nothing.
"""

import posixpath
from bisect import bisect_right

from _common import (
    BRIEF,
    CODE,
    LINK,
    LIST_MARK,
    STAGE,
    Finding,
    Page,
    Report,
    RunRecord,
    UnreadableError,
    Workspace,
    build_parser,
    compare_input,
    find_flows,
    find_links,
    find_place,
    fold,
    is_dividing_line,
    is_table_start,
    open_workspace,
    print_report,
    read_brief,
    read_checker,
    read_list,
    read_page,
    read_record,
    read_verdict,
    read_words,
    resolve_disk_path,
    run,
    split_blocks,
    split_quote,
    take_definitions,
    without_list_marks,
)

ENTRY_FILE = "AGENTS.md"
LISTING_FILE = "_listing.md"
FILE_BUDGET = 4_096
GAP_MARK = "Fill in:"

MISSING_PART_MESSAGES = (
    ("Reads", 'nothing says what this stage reads. Add a "Reads" section with a list.'),
    ("Does", 'nothing says what this stage does. Add a "Does" section with a list.'),
    ("Writes", 'nothing says what this stage writes. Add a "Writes" section with a list.'),
    ("Gate", 'nothing says how this stage is checked. Add a "Gate" section with a list.'),
)


def _is_within(path: str, folder: str) -> bool:
    """Return whether path is folder itself or inside it."""
    if folder == ".":
        return True
    return path == folder or path.startswith(f"{folder}/")


def _join_names(names: list[str]) -> str:
    """Format two or more names as a plain English list."""
    if len(names) == 2:
        return f"{names[0]} and {names[1]}"
    return f"{', '.join(names[:-1])} and {names[-1]}"


def _find_table_lines(lines: list[str]) -> tuple[set[int], set[int]]:
    """Return table header/divider lines and table data row lines."""
    skip: set[int] = set()
    data: set[int] = set()
    in_table = False
    previous_quotes = 0
    for number, line in enumerate(lines, start=1):
        quotes, body = split_quote(line)
        heading = bool(body.lstrip(" ").startswith("#")) and _is_atx_heading(body)
        is_line = is_dividing_line(body)
        is_item = LIST_MARK.match(body) is not None
        below = split_quote(lines[number])[1] if number < len(lines) else ""
        in_table = in_table and bool(body.strip()) and quotes == previous_quotes
        in_table = in_table and not (heading or is_item or is_line)
        starts_table = not in_table and is_table_start(body, below)
        previous_quotes = quotes
        if starts_table:
            skip.add(number)
            skip.add(number + 1)
            in_table = True
        elif in_table and number not in skip:
            data.add(number)
    return skip, data


def _is_atx_heading(body: str) -> bool:
    """Return whether a line without quote marks is an ATX heading."""
    marks = body.lstrip(" ")
    if len(body) - len(marks) > 3:
        return False
    words = marks.lstrip("#")
    level = len(marks) - len(words)
    return 1 <= level <= 6 and words[:1] in ("", " ", "\t")


def _is_router(path: str, page: Page, linked_lines: list[int]) -> bool:
    """Return whether a Markdown file counts as a router."""
    if path == ENTRY_FILE or posixpath.basename(path) == LISTING_FILE:
        return True
    heading_lines = {heading.line for heading in page.headings}
    skip_lines, data_lines = _find_table_lines(page.lines)
    pieces: list[tuple[int, int]] = []
    seen_rows: set[int] = set()
    targets: dict[str, str] = {}
    for block in split_blocks(page.lines):
        block = take_definitions(block, targets)
        if not block.text.strip():
            continue
        if block.line in heading_lines or block.line in skip_lines:
            continue
        if block.line in data_lines:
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


def _read_list_ranges(page: Page, title: str) -> list[tuple[int, int, str]]:
    """Return (start, end, text) for list items under "## title"."""
    levels = {heading.line: heading for heading in page.headings}
    items: list[tuple[int, int, str]] = []
    is_inside = is_item = after_gap = False
    for number, line in enumerate(page.lines, start=1):
        if heading := levels.get(number):
            is_item = False
            if heading.level <= 2:
                name = read_words(heading.text).strip().lower()
                is_inside = heading.level == 2 and name == title.lower()
        elif is_inside and line[:2].strip() and LIST_MARK.match(line):
            items.append((number, number, without_list_marks(line)))
            is_item = True
        elif line.strip():
            is_item = is_item and (line[0] in " \t" or not after_gap)
            if is_item:
                first, _, text = items[-1]
                items[-1] = (first, number, f"{text}\n{line.strip()}")
        after_gap = not line.strip()
    return items


def _find_runs(
    workspace: Workspace,
) -> tuple[list[str], dict[str, list[str]], set[tuple[str, str]]]:
    """Return begun runs, numbered folders, and stages with files."""
    run_folders = sorted(
        folder for folder in workspace.folders if posixpath.dirname(folder) == "runs"
    )
    run_set = set(run_folders)
    children: dict[str, set[str]] = {folder: set() for folder in run_folders}
    folder_set = set(workspace.folders)
    with_files: set[tuple[str, str]] = set()
    file_set = set(workspace.files)
    for path in (*workspace.files, *workspace.folders):
        if not path.startswith("runs/"):
            continue
        parts = path.split("/", 3)
        if len(parts) < 3:
            continue
        run_folder = f"{parts[0]}/{parts[1]}"
        if run_folder not in run_set:
            continue
        children[run_folder].add(parts[2])
        if len(parts) == 4 and path in file_set:
            with_files.add((run_folder, parts[2]))
    begun: list[str] = []
    run_stages: dict[str, list[str]] = {}
    for folder in run_folders:
        direct = children[folder]
        if not direct:
            continue
        if direct == {"inputs"} and f"{folder}/inputs" in folder_set:
            continue
        begun.append(folder)
        run_stages[folder] = sorted(
            name for name in direct if STAGE.fullmatch(name) and f"{folder}/{name}" in folder_set
        )
    return begun, run_stages, with_files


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
    """Runs all workspace rules except move-list."""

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
            for start, end, text in _read_list_ranges(page, title):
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
            if not any(_is_within(target, scope) for scope in allowed_scopes):
                message = (
                    f"`{link.target}` isn't in this brief's \"Write scope\"."
                    f" Add it there, or write to `{stage}/`."
                )
                self.findings.append(Finding("write-scope", brief_path, link.line, message))

    def _check_runs(self) -> None:
        begun, run_stages_map, with_files = _find_runs(self._workspace)
        self.run_count = len(begun)
        for run_folder in begun:
            self._check_one_run(run_folder, run_stages_map[run_folder], with_files)

    def _read_run_record(self, run_folder: str) -> RunRecord | None:
        record_path = f"{run_folder}/run.md"
        if record_path not in self._files:
            return None
        text = self._read_text(record_path)
        if text is None:
            return None
        return read_record(text, record_path)

    def _choose_flow(self, record: RunRecord | None) -> str | None:
        if record is not None and record.flow is not None:
            return record.flow if record.flow in self._flows else None
        if len(self._flows) == 1:
            return next(iter(self._flows))
        return None

    def _check_one_run(
        self, run_folder: str, run_stages: list[str], with_files: set[tuple[str, str]]
    ) -> None:
        record = self._read_run_record(run_folder)
        flow = self._choose_flow(record)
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
