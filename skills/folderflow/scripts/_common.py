"""What all folderflow tools share: arguments, files, Markdown, reports.

How it behaves is written down in FSD-002. It isn't a tool itself.
"""

import argparse
import hashlib
import html
import json
import os
import posixpath
import re
import shutil
import stat
import subprocess
import sys
import unicodedata
from bisect import bisect_left, bisect_right
from collections.abc import Callable, Iterable, Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import NamedTuple
from urllib.parse import unquote

VERSION = "0.1.0-alpha.1"


def stop_old_python(version: tuple = tuple(sys.version_info[:3])) -> None:
    """Stop with a clear message if this Python is too old."""
    # An old Python has to get this far. So this file uses no syntax
    # that's newer than Python 3.8, and nothing above needs a newer one.
    if version < (3, 11):
        name = Path(sys.argv[0]).name
        needs = "folderflow needs Python 3.11 or later."
        this = ".".join(str(number) for number in version[:2])
        print(f"{name}: error: {needs} This is Python {this}.", file=sys.stderr)
        sys.exit(2)


stop_old_python()

BIGGEST_TEXT = 10 * 1024 * 1024
TEMPLATE_FOLDERS = ("presets", "templates")
NAMES_SHOWN = 10


class UnreadableError(Exception):
    """A file that can't be read as text. The message says why."""

    def __init__(self, message: str, path: str = "") -> None:
        """Keep the message and, if known, the path that failed."""
        super().__init__(message)
        self.path = path


class Finding(NamedTuple):
    """One thing that needs attention."""

    rule: str
    path: str
    line: int | None
    message: str


class Skipped(NamedTuple):
    """Something that was left out, and why."""

    path: str
    reason: str


# Starting a tool


def build_parser(
    tool: str,
    description: str,
    *,
    allow_empty: bool = True,
    include_templates: bool = True,
) -> argparse.ArgumentParser:
    """Return a parser with the arguments that every check has."""
    parser = argparse.ArgumentParser(
        prog=f"{tool}.py", description=description, allow_abbrev=False
    )
    parser.add_argument("folder", help="the workspace folder")
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    if allow_empty:
        parser.add_argument(
            "--allow-empty", action="store_true", help="finding nothing to check is fine"
        )
    if include_templates:
        parser.add_argument(
            "--include-templates", action="store_true", help="check template folders too"
        )
    parser.add_argument(
        "--include-ignored", action="store_true", help="read the files that git ignores too"
    )
    parser.add_argument("--version", action="version", version=f"folderflow {VERSION}")
    return parser


def run(main: Callable[[], int]) -> None:
    """Run a tool's main function, and stop with its exit code."""
    for stream in (sys.stdout, sys.stderr):
        # Windows would use another encoding, and other line ends.
        stream.reconfigure(encoding="utf-8", errors="backslashreplace", newline="\n")
    try:
        code = main()
        sys.stdout.flush()
    except BrokenPipeError:
        # Whoever read the output has stopped, as "head" does. Python
        # would complain about that once more on its way out.
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        code = 1
    sys.exit(code)


# The workspace


class Place(NamedTuple):
    """Where a path in the workspace leads.

    The state is "ok", "missing", "spelling", "ignored" or "shortcut".
    """

    state: str
    path: str


class Workspace:
    """The files of one folder, and everything that was skipped."""

    def __init__(self, folder: str, *, templates: bool = False, ignored: bool = False) -> None:
        """Find the files. The two flags include what's skipped."""
        self.name = folder
        self.root = Path(folder).resolve()
        self.files: list[str] = []
        self.folders: list[str] = []
        self.skipped: list[Skipped] = []
        self.findings: list[Finding] = []
        self.notices: list[str] = []
        self._include_templates = templates
        self._names: dict[Path, tuple[set[str], dict[str, str]]] = {}
        self._uses_git = not ignored and self._is_in_git()
        self._ignored = self._list_ignored() if self._uses_git else set()
        if "." in self._ignored:
            self.skipped.append(Skipped(".", "git ignores it"))
        else:
            self._find_files()

    @property
    def markdown(self) -> list[str]:
        """The paths of the Markdown files."""
        return [path for path in self.files if is_markdown(path)]

    def skip_inner_workspaces(self) -> None:
        """Leave out every folder further down with an entry file."""
        for path in [path for path in self.files if path.endswith("/AGENTS.md")]:
            folder = path.removesuffix("/AGENTS.md")
            if folder not in self.folders:  # inside one that's left out
                continue
            inside = f"{folder}/"
            self.files = [name for name in self.files if not name.startswith(inside)]
            self.folders = [
                name for name in self.folders if name != folder and not name.startswith(inside)
            ]
            self.skipped.append(Skipped(folder, "a workspace of its own"))
        self.skipped.sort()

    def read(self, path: str) -> str:
        """Return the text of a file in the workspace."""
        return read_text(self.root / path)

    def contains(self, path: Path) -> bool:
        """Return whether a path without shortcuts is in here."""
        return path == self.root or self.root in path.parents

    def locate(self, path: str) -> Place:
        """Follow a path from the top, one name at a time.

        That way capitals count on every system, and a shortcut is seen
        before anything behind it is.
        """
        here = self.root
        walked: list[str] = []
        exact = True
        for name in path.split("/"):
            if name == ".git":
                return Place("ignored", path)
            names, by_folded_name = self._list_names(here)
            if name not in names:
                if fold(name) not in by_folded_name:
                    return Place("missing", path)
                name = by_folded_name[fold(name)]
                exact = False
            here /= name
            walked.append(name)
            if is_shortcut(here):
                here = Path(os.path.realpath(here))
                if not self.contains(here):
                    return Place("shortcut", "/".join(walked))
                if not here.exists():
                    return Place("missing", path)
                walked = list(here.relative_to(self.root).parts)
        found = "/".join(walked) or "."
        if self._is_ignored(found):
            return Place("ignored", found)
        return Place("ok" if exact else "spelling", found)

    def find_ignored(self, paths: Iterable[str]) -> set[str]:
        """Return those of some missing paths that git would ignore."""
        if not self._uses_git:
            return set()
        # A rule such as "media/" only fits a name that ends in a slash.
        # Nobody can tell whether the missing thing was a folder.
        questions = [name for path in sorted(paths) for name in (path, f"{path}/")]
        return {name.rstrip("/") for name in self._ask_which_are_ignored(questions)}

    def _ask_which_are_ignored(self, paths: list[str]) -> list[str]:
        if not paths:
            return []
        given = b"".join(os.fsencode(path) + b"\0" for path in paths)
        answer = self._ask_git("check-ignore", "-z", "--stdin", given=given)
        if answer.returncode in (0, 1):
            return split_names(answer.stdout)
        # One path that git can't judge, such as one behind a shortcut,
        # stops it for all of them. So ask about each half.
        half = len(paths) // 2
        if not half:
            return []
        return self._ask_which_are_ignored(paths[:half]) + self._ask_which_are_ignored(
            paths[half:]
        )

    def _ask_git(self, *question: str, given: bytes = b"") -> subprocess.CompletedProcess[bytes]:
        settings = {name: value for name, value in os.environ.items() if name[:4] != "GIT_"}
        settings |= {"GIT_OPTIONAL_LOCKS": "0", "LC_ALL": "C"}
        # The setting can name a program for git to start (FSD-002.9).
        command = [find_git(), "-c", "core.fsmonitor=false", "-C", str(self.root), *question]
        return subprocess.run(command, input=given, capture_output=True, env=settings, check=False)

    def _is_in_git(self) -> bool:
        if not find_git():
            self.notices.append("git isn't installed, so files that it ignores weren't skipped")
            return False
        answer = self._ask_git("rev-parse", "--is-inside-work-tree")
        if answer.returncode and b"not a git repository" not in answer.stderr:
            self._say_git_refused()
        return answer.stdout.strip() == b"true"

    def _list_ignored(self) -> set[str]:
        question = ("ls-files", "-z", "--others", "--ignored", "--exclude-standard")
        # With "--directory", git names a folder instead of all its
        # files. It fails if the workspace is in an ignored folder.
        for options in (("--directory",), ()):
            answer = self._ask_git(*question, *options)
            if not answer.returncode:
                names = split_names(answer.stdout)
                return {unicodedata.normalize("NFC", name.rstrip("/")) for name in names}
        self._say_git_refused()
        self._uses_git = False
        return set()

    def _say_git_refused(self) -> None:
        self.notices.append("git refused to answer, so files that it ignores weren't skipped")

    def _is_ignored(self, path: str) -> bool:
        if not self._ignored:
            return False
        parts = unicodedata.normalize("NFC", path).split("/")
        return any("/".join(parts[: end + 1]) in self._ignored for end in range(len(parts)))

    def _find_files(self) -> None:
        folders = [""]
        while folders:
            folder = folders.pop()
            try:
                with os.scandir(self.root / folder) as entries:
                    found = list(entries)
            except OSError as error:
                message = f"this folder can't be opened: {error.strerror}."
                self.findings.append(Finding("read", folder.rstrip("/") or ".", None, message))
                continue
            for entry in found:
                path = f"{folder}{entry.name}"
                is_folder = entry.is_dir(follow_symlinks=False)
                reason = self._find_reason_to_skip(path, entry, is_folder=is_folder)
                if reason:
                    self.skipped.append(Skipped(path, reason))
                elif is_folder and entry.name != ".git":
                    self.folders.append(path)
                    folders.append(f"{path}/")
                elif entry.name != ".git":
                    self.files.append(path)
        self.files.sort()
        self.folders.sort()
        self.skipped.sort()

    def _find_reason_to_skip(self, path: str, entry: os.DirEntry, *, is_folder: bool) -> str:
        if entry.name == ".git":
            return ""
        if is_shortcut(Path(entry.path)):
            return "a shortcut"
        if self._is_ignored(path):
            return "git ignores it"
        if is_folder and os.path.lexists(Path(entry.path, ".git")):
            return "a git repository of its own"
        if is_folder and entry.name in TEMPLATE_FOLDERS and not self._include_templates:
            return "a template folder"
        return ""

    def _list_names(self, folder: Path) -> tuple[set[str], dict[str, str]]:
        if folder not in self._names:
            try:
                names = sorted(path.name for path in folder.iterdir())
            except OSError:  # it's a file, or it can't be opened
                names = []
            self._names[folder] = set(names), {fold(name): name for name in names}
        return self._names[folder]


def open_workspace(parser: argparse.ArgumentParser, arguments: argparse.Namespace) -> Workspace:
    """Return the workspace, or stop if there's no such folder."""
    folder = arguments.folder
    if not os.path.lexists(folder):
        parser.error(f"{folder}: there is no folder with this name")
    if not Path(folder).is_dir():
        parser.error(f"{folder}: this is a file, not a folder")
    return Workspace(
        folder,
        templates=getattr(arguments, "include_templates", False),
        ignored=arguments.include_ignored,
    )


def find_git() -> str:
    """Return where git is, or an empty text if it isn't installed."""
    # Windows would look in the current folder first. That can be the
    # workspace, and a program in there isn't ours to start.
    for folder in os.environ.get("PATH", "").split(os.pathsep):
        if Path(folder).is_absolute() and (git := shutil.which(str(Path(folder, "git")))):
            return git
    return ""


def split_names(output: bytes) -> list[str]:
    """Return the names in what git printed with "-z"."""
    return [os.fsdecode(name) for name in output.split(b"\0") if name]


def is_markdown(path: str) -> bool:
    """Return whether a file's name says that it's Markdown."""
    return path.lower().endswith(".md")


def is_shortcut(path: Path) -> bool:
    """Return whether this is a symbolic link, or a junction."""
    details = path.lstat()
    junction = getattr(stat, "IO_REPARSE_TAG_MOUNT_POINT", None)
    tag = getattr(details, "st_reparse_tag", 0)
    return stat.S_ISLNK(details.st_mode) or bool(tag and tag == junction)


def fold(name: str) -> str:
    """Return the same text for names that Windows or a Mac mixes up."""
    folded = []
    for character in unicodedata.normalize("NFD", name):
        # Both compare letter by letter. So "ß" isn't "SS", although
        # that's what Python makes of it.
        upper = character.upper()
        lower = (upper if len(upper) == 1 else character).lower()
        folded.append(lower if len(lower) == 1 else character)
    return "".join(folded)


def read_text(path: Path) -> str:
    """Return the text of a file, with the same line ends everywhere."""
    try:
        if not stat.S_ISREG(path.stat().st_mode):
            message = "this isn't an ordinary file, so it wasn't read."
            raise UnreadableError(message)
        with path.open("rb") as file:
            content = file.read(BIGGEST_TEXT + 1)
    except OSError as error:
        message = f"this file can't be opened: {error.strerror}."
        raise UnreadableError(message) from error
    if len(content) > BIGGEST_TEXT:
        message = "this file is over 10 MB, so it wasn't read."
        message += " Split it, or keep it out of the workspace."
        raise UnreadableError(message)
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        message = "this file isn't UTF-8 text. Save it again as UTF-8."
        raise UnreadableError(message) from error
    return text.replace("\r\n", "\n").replace("\r", "\n")


def write_text(path: Path, text: str) -> None:
    """Write a file in one step, so nobody ever finds half of it."""
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    # "x" stops if someone else has a file with this name.
    with temporary.open("x", encoding="utf-8", newline="\n") as file:
        try:
            file.write(text)
            file.close()
            os.replace(temporary, path)
        except BaseException:
            file.close()
            temporary.unlink()
            raise


# Headers

FIELD = re.compile(r"([^\W\d_][\w-]*):(?: +(.*))?")
# What other apps start a list or a longer value with.
LONGER_VALUE = ("[", "{", "&", "*", "!", "|", ">")
NEEDS_QUOTES = ("]", "}", ",", "%", "@", "`", "#", "- ", "? ")


class Header(NamedTuple):
    """The fields at the top of a file.

    A value is None if it's a list, or longer than a line of text.
    """

    fields: dict[str, str | None]
    length: int  # in lines, 0 if there's no header
    problems: list[tuple[int, str]]


def read_header(text: str) -> Header:
    """Read the header of a file, as the format for listings says."""
    lines = text.split("\n")
    header = Header({}, 0, [])
    if lines[0].rstrip() != "---":
        return header
    length = next((n for n, line in enumerate(lines[1:], 2) if line.rstrip() == "---"), 0)
    if not length:
        header.problems.append(
            (1, "the header never ends. Add a line with `---` after its last field.")
        )
        return header
    name = ""
    for number, line in enumerate(lines[1 : length - 1], start=2):
        if "\t" in line:
            header.problems.append((number, "the header has a tab here. Use spaces."))
        elif not line.strip() or line.startswith("#"):
            continue
        elif name and (line.startswith((" ", "- ")) or line.rstrip() == "-"):
            header.fields[name] = None  # a list, or a longer value
        elif not (field := FIELD.fullmatch(line.rstrip())):
            header.problems.append((number, "this line of the header isn't `name: value`."))
        elif field[1] in header.fields:
            header.problems.append((number, f"the header has `{field[1]}` twice."))
        else:
            name = field[1]
            header.fields[name], problem = read_value(field[2] or "")
            if problem:
                header.problems.append((number, f"the value of `{name}` {problem}"))
    return header._replace(length=length)


def read_value(value: str) -> tuple[str | None, str]:
    """Return the text of a value, and what's wrong with it."""
    mark = value[:1]
    if mark in ("'", '"'):
        inside = value[1:-1]
        if len(value) < 2 or value[-1] != mark:
            return None, "starts with a quotation mark. Close it at the end of the same line."
        if mark in inside or (mark == '"' and "\\" in inside):
            return None, ""  # other apps read these marks as something else
        return inside, ""
    if value.startswith(LONGER_VALUE):
        return None, ""
    wrong = value.startswith(NEEDS_QUOTES) or value in ("-", "?")
    if wrong or ": " in value or " #" in value or value.endswith(":"):
        return None, "needs quotes around it."
    return value, ""


# Markdown, line by line

FENCE = re.compile(r"(`{3,}|~{3,})(.*)")
QUOTE_MARKS = re.compile(r"(?: {0,3}> ?)+")
LIST_MARK = re.compile(r"\s*(?:[-+*]|\d{1,9}[.)])(?:\s+|$)")
NEXT_LIST_MARK = re.compile(r" {0,3}(?:[-+*]|\d{1,9}[.)])(?: {1,4}(?=\S)| *$)")
COMMENT = re.compile(r" {0,3}<!--")
COMMENT_END = "-->"
TAG = re.compile(r"<[^<>]+>")
UNDERLINE = re.compile(r" {0,3}(=+|-+)[ \t]*")


class Link(NamedTuple):
    """One link. The kind is "link", "undefined" or "web"."""

    line: int
    text: str
    target: str
    kind: str = "link"


class Heading(NamedTuple):
    """One heading, with its text as it's written."""

    line: int
    level: int
    text: str


class Block(NamedTuple):
    """A piece of text in which links are looked for on their own."""

    line: int
    text: str
    is_paragraph: bool = True
    kind: str = "paragraph"


class Hidden(NamedTuple):
    """A code block or a comment that's still open."""

    ending: str  # the marks that would end it
    line: int  # where it started
    quotes: int
    indent: int  # of the list item that it's in


class Page(NamedTuple):
    """What a Markdown file holds, without its code and comments."""

    lines: list[str]
    links: list[Link]
    headings: list[Heading]
    marks: set[str]  # anchors written in HTML
    name_links: int  # how many are written as [[name]]
    problems: list[tuple[int, str]]


def read_page(text: str) -> Page:
    """Read a Markdown file."""
    lines = text.split("\n")
    length = read_header(text).length
    lines, problems = hide_code_and_comments([""] * length + lines[length:])
    page = Page(lines, [], find_headings(lines), set(), 0, problems)
    targets: dict[str, str] = {}
    blocks = [take_definitions(block, targets) for block in split_blocks(lines)]
    name_links = 0
    for block in blocks:
        reader = LinkReader(block, targets)
        reader.read()
        page.links.extend(reader.links)
        page.marks.update(reader.marks)
        name_links += reader.name_links
    return page._replace(name_links=name_links)


def split_quote(line: str) -> tuple[int, str]:
    """Return how many quotes a line is in, and what it says there."""
    marks = QUOTE_MARKS.match(line) if ">" in line else None
    return (marks[0].count(">"), line[marks.end() :]) if marks else (0, line)


def without_list_marks(text: str) -> str:
    """Return a line without the marks of the list items it starts."""
    place = 0
    while place < len(text) and (mark := LIST_MARK.match(text, place)):
        place = mark.end()
    return text[place:]


def hide_code_and_comments(lines: list[str]) -> tuple[list[str], list[tuple[int, str]]]:
    """Return the lines with code blocks and comments left empty."""
    shown: list[str] = []
    hidden = None
    items: list[int] = []  # where the text of each open list item starts
    items_quotes = 0
    for number, line in enumerate(lines, start=1):
        quotes, body = split_quote(line)
        wide = body.expandtabs(4)
        indent = len(wide) - len(wide.lstrip(" "))
        if hidden and (quotes < hidden.quotes or (wide.strip() and indent < hidden.indent)):
            hidden = None  # its quote or list item ended, and so did it
        if hidden:
            is_end, rest = read_ending(body, hidden.ending)
            if is_end and (quotes == hidden.quotes or hidden.ending == COMMENT_END):
                hidden = None
            shown.append(rest)
            continue
        if wide.strip():
            if quotes != items_quotes:
                items, items_quotes = [], quotes
            items = [start for start in items if start <= indent]
            place = 0
            while place < len(wide) and (mark := NEXT_LIST_MARK.match(wide, place)):
                place = mark.end()
                items.append(place)
            indent = place or indent
        around = max((start for start in items if start <= indent), default=0)
        text = without_list_marks(body)
        opening = FENCE.match(text.lstrip())
        if opening and not (opening[1][0] == "`" and "`" in opening[2]):
            hidden = Hidden(opening[1], number, quotes, around)
            shown.append("")
        elif COMMENT.match(text):
            is_end, rest = read_ending(text, COMMENT_END)
            hidden = None if is_end else Hidden(COMMENT_END, number, quotes, around)
            shown.append(rest)
        else:
            shown.append(line)
    if not hidden:
        return shown, []
    what = "comment" if hidden.ending == COMMENT_END else "code block"
    problem = f"a {what} starts here and never ends, so nothing after it can be checked."
    return shown, [(hidden.line, problem)]


def read_ending(line: str, ending: str) -> tuple[bool, str]:
    """Return whether a line is the end, and what's left after it."""
    if ending == COMMENT_END:
        _, end, rest = line.partition(ending)
        # Markdown isn't read on the rest of this line, but HTML is.
        return bool(end), " ".join(TAG.findall(rest))
    marks = line.strip()
    return marks.startswith(ending) and not marks.strip(ending[0]), ""


def read_heading(text: str) -> tuple[int, str] | None:
    """Return the level and the text of a line such as "## Title"."""
    if "#" not in text:
        return None
    marks = text.lstrip(" ")
    words = marks.lstrip("#")
    level = len(marks) - len(words)
    if len(text) - len(marks) > 3 or not 1 <= level <= 6 or words[:1] not in ("", " ", "\t"):
        return None
    words = words.strip()
    shorter = words.rstrip("#")
    if not shorter or shorter[-1] in " \t":
        words = shorter.rstrip()
    return level, words


def find_headings(lines: list[str]) -> list[Heading]:
    """Return the headings of a page, in both ways to write them."""
    headings = []
    for number, line in enumerate(lines, start=1):
        quotes, body = split_quote(line)
        if heading := read_heading(without_list_marks(body)):
            headings.append(Heading(number, *heading))
        elif number < len(lines) and lines[number].strip(" >\t-=") == "" and body.strip():
            below_quotes, below = split_quote(lines[number])
            underline = UNDERLINE.fullmatch(below)
            is_text = "|" not in body and not LIST_MARK.match(body)
            if underline and below_quotes == quotes and is_text:
                level = 1 if underline[1][0] == "=" else 2
                headings.append(Heading(number, level, body.strip()))
    return headings


def split_cells(row: str) -> list[str]:
    """Return the cells of a table row."""
    cells = [""]
    for part in re.split(r"(\\.|\|)", row):
        if part == "|":
            cells.append("")
        else:
            cells[-1] += "|" if part == "\\|" else part
    return cells


def is_table_start(row: str, below: str) -> bool:
    """Return whether a line is the first one of a table."""
    if "|" not in row or "-" not in below:
        return False
    rule = split_cells(below.strip().strip("|"))
    if not all(re.fullmatch(r":?-+:?", cell.strip()) for cell in rule):
        return False
    return len(split_cells(row.strip().strip("|"))) == len(rule)


def is_dividing_line(text: str) -> bool:
    """Return whether a line only underlines, or divides the page."""
    if text.strip("*_-= \t"):
        return False
    marks = text.split()
    kinds = set("".join(marks))
    if len(kinds) != 1 or len(text) - len(text.lstrip(" ")) > 3:
        return False
    is_long = sum(len(part) for part in marks) >= 3
    return kinds <= set("*_-") and is_long or kinds <= set("=-") and len(marks) == 1


def split_blocks(lines: list[str]) -> Iterator[Block]:
    """Return the pieces of a page: no link goes across two of them."""
    paragraph: list[str] = []
    first = 0
    previous_quotes = 0
    in_table = False
    table_rule_line = 0
    for number, line in enumerate(lines, start=1):
        quotes, body = split_quote(line)
        heading = read_heading(without_list_marks(body))
        is_line = is_dividing_line(body)
        is_item = LIST_MARK.match(body) is not None
        below = split_quote(lines[number])[1] if number < len(lines) else ""
        in_table = in_table and bool(body.strip()) and quotes == previous_quotes
        in_table = in_table and not (heading or is_item or is_line)
        starts_table = not in_table and is_table_start(body, below)
        ends_paragraph = heading or is_item or is_line or starts_table
        ends_paragraph = ends_paragraph or quotes > previous_quotes
        if paragraph and (ends_paragraph or not body.strip()):
            yield Block(first, "\n".join(paragraph))
            paragraph = []
        previous_quotes = quotes
        if in_table or starts_table:
            if starts_table:
                in_table = True
                table_rule_line = number + 1
                kind = "table-head"
            elif number == table_rule_line:
                kind = "table-rule"
            else:
                kind = "table-row"
            for cell in split_cells(body):
                yield Block(number, cell, is_paragraph=False, kind=kind)
        elif heading:
            yield Block(number, heading[1], is_paragraph=False, kind="heading")
        elif not is_line and without_list_marks(body).strip():
            first = first if paragraph else number
            paragraph.append(without_list_marks(body) if is_item else body)
    if paragraph:
        yield Block(first, "\n".join(paragraph))


def read_list_ranges(page: Page, title: str) -> list[tuple[int, int, str]]:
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
            # After an empty line, only indented text is still the item.
            is_item = is_item and (line[0] in " \t" or not after_gap)
            if is_item:
                first, _, text = items[-1]
                items[-1] = (first, number, f"{text}\n{line.strip()}")
        after_gap = not line.strip()
    return items


def read_list(page: Page, title: str) -> list[tuple[int, str]]:
    """Return the items of the lists under "## title", with lines."""
    return [(start, text) for start, _, text in read_list_ranges(page, title)]


# Markdown, inside a line

PUNCTUATION = frozenset("!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~")
STOP = re.compile(r"[\\`<!\[\]]")
GAP = re.compile(r"[ \t\n]*")
TARGET_STOP = re.compile(r"[\\()\0-\x20\x7f]")
LABEL = re.compile(r"\[((?:[^\[\]\\]|\\.){0,999})\]", re.DOTALL)
DEFINITION = re.compile(r" {0,3}\[((?:[^\[\]\\]|\\.){1,999})\]:[ \t]*\n?[ \t]*", re.DOTALL)
WEB_ADDRESS = re.compile(r"<([A-Za-z][A-Za-z0-9+.-]{1,31}:[^\s<>]*|[\w.+-]+@[\w-]+(?:\.[\w-]+)+)>")
TAG_NAME = re.compile(r"/?([A-Za-z][A-Za-z0-9-]*)")
TAG_FIELD = re.compile(r"[A-Za-z_:][\w:.-]*")
TAG_VALUE = re.compile(r"\"[^\"]*\"|'[^']*'|[^\s\"'=<>`]+")


def unescape(text: str) -> str:
    """Return a text with its backslashes and HTML codes read."""
    parts = re.split(r"\\(.)", text, flags=re.DOTALL)
    result = html.unescape(parts[0])
    for escaped, rest in zip(parts[1::2], parts[2::2], strict=True):
        result += escaped if escaped in PUNCTUATION else f"\\{escaped}"
        result += html.unescape(rest)
    return result


def read_label(label: str) -> str:
    """Return a label in the form in which two are compared."""
    return " ".join(label.split()).casefold()


def read_target(text: str, start: int) -> tuple[str, int] | None:
    """Return the target that starts here, and where it ends."""
    if text.startswith("<", start):
        end = start + 1
        while end < len(text) and text[end] not in "<>\n":
            end += 2 if text[end] == "\\" else 1
        return (text[start + 1 : end], end + 1) if text.startswith(">", end) else None
    end, depth = start, 0
    while stop := TARGET_STOP.search(text, end):
        end = stop.start()
        if stop[0] == "\\":
            end += text[end + 1 : end + 2] in PUNCTUATION
        elif stop[0] == "(":
            depth += 1
            if depth > 32:  # GitHub's limit, too
                return None
        elif stop[0] == ")" and depth:
            depth -= 1
        else:
            break
        end += 1
    else:
        end = len(text)
    return None if depth else (text[start:end], end)


def skip_title(text: str, start: int) -> int | None:
    """Return where the title that starts here ends."""
    closing = {'"': '"', "'": "'", "(": ")"}.get(text[start : start + 1])
    if not closing:
        return None
    end = start + 1
    while end < len(text):
        if text[end] == "\\":
            end += 1
        elif text[end] == closing:
            return end + 1
        elif closing == ")" and text[end] == "(":
            return None
        end += 1
    return None


def take_definitions(block: Block, targets: dict[str, str]) -> Block:
    """Move lines such as "[voice]: voice.md" from a block to a dict."""
    line, text, place = block.line, block.text, 0
    while block.is_paragraph and (start := DEFINITION.match(text, place)):
        found = read_target(text, start.end())
        if not start[1].strip() or start[1].startswith("^") or not found:
            break
        target, end = found
        if end == start.end():
            break
        stop = find_line_end(text, end)
        gap = GAP.match(text, end).end()
        title_end = skip_title(text, gap) if gap > end else None
        if title_end and not text[title_end : find_line_end(text, title_end)].strip():
            stop = find_line_end(text, title_end)
        elif text[end:stop].strip():
            break
        targets.setdefault(read_label(start[1]), target)
        line += text.count("\n", place, stop + 1)
        place = stop + 1
    return block._replace(line=line, text=text[place:])


def find_line_end(text: str, start: int) -> int:
    """Return where the line that goes on here ends."""
    end = text.find("\n", start)
    return len(text) if end < 0 else end


class LinkReader:
    """Finds the links in a block. It reads forward, and only once."""

    def __init__(self, block: Block, targets: dict[str, str]) -> None:
        """Get ready to read a block, with the page's definitions."""
        self.links: list[Link] = []
        self.marks: set[str] = set()
        self.name_links = 0
        self._text = block.text
        self._first_line = block.line
        self._targets = targets
        self._line_ends = [place.start() for place in re.finditer("\n", block.text)]
        self._code_marks: dict[int, list[int]] = {}
        for marks in re.finditer("`+", block.text):
            self._code_marks.setdefault(len(marks[0]), []).append(marks.start())
        self._open: list[tuple[int, bool]] = []  # brackets: place, is an image
        self._newest_open = -1
        self._already_linked = 0  # open brackets that are around a link
        self._comments_end = True

    def read(self) -> None:
        """Find every link in the block."""
        text = self._text
        place = 0
        while stop := STOP.search(text, place):
            place = stop.start()
            if stop[0] == "\\":
                place += 2
            elif stop[0] == "`":
                place = self._skip_code(place)
            elif stop[0] == "<":
                place = self._read_tag(place)
            elif stop[0] == "]":
                place = self._close_bracket(place)
            else:
                is_image = stop[0] == "!"
                if text.startswith("[", place + is_image):
                    self._newest_open = place + is_image
                    self._open.append((self._newest_open, is_image))
                    place += is_image
                place += 1

    def _add(self, place: int, text: str, target: str, kind: str = "link") -> None:
        line = self._first_line + bisect_right(self._line_ends, place)
        self.links.append(Link(line, text, target, kind))

    def _skip_code(self, start: int) -> int:
        marks = re.compile("`+").match(self._text, start)
        same = self._code_marks.get(len(marks[0]), [])
        closing = bisect_left(same, marks.end())
        return same[closing] + len(marks[0]) if closing < len(same) else marks.end()

    def _read_tag(self, start: int) -> int:
        if self._text.startswith("<!--", start):
            end = self._text.find("-->", start + 4) if self._comments_end else -1
            self._comments_end = end >= 0
            return end + 3 if end >= 0 else start + 1
        if address := WEB_ADDRESS.match(self._text, start):
            self._add(start, address[1], address[1], "web")
            return address.end()
        fields: dict[str, str] = {}
        end = read_tag_fields(self._text, start, fields)
        if not end:
            return start + 1
        for name in ("href", "src"):
            if name in fields:
                self._add(start, "", fields[name].strip())
        self.marks.update(fields[name] for name in ("id", "name") if fields.get(name))
        return end

    def _close_bracket(self, place: int) -> int:
        after = place + 1
        if not self._open:
            return after
        start, is_image = self._open.pop()
        can_link = is_image or len(self._open) >= self._already_linked
        self._already_linked = min(self._already_linked, len(self._open))
        if not can_link:  # a link can't hold another link
            return after
        words = self._text[start + 1 : min(place, start + 1000)]
        found = self._read_inline_target(after)
        if not found:
            label = LABEL.match(self._text, after)
            named = label[1] if label and label[1].strip() else ""
            # Without a label of its own, the text is the label. It
            # can't have other brackets in it.
            can_be_label = self._newest_open == start and place - start <= 1000
            key = read_label(named or (words if can_be_label else ""))
            if key in self._targets:
                found = self._targets[key], label.end() if label else after
            elif label and key and "^" not in (words[:1], key[:1]):
                self._add(start, words, named or words, "undefined")
                return label.end()
        if not found:
            self._count_name_link(start, place)
            return after
        self._add(start, words, unescape(found[0]))
        if not is_image:
            self._already_linked = len(self._open)
        return found[1]

    def _count_name_link(self, start: int, place: int) -> None:
        is_doubled = self._open and self._open[-1][0] == start - 1
        rest = self._text[place + 1 : place + 3]
        if is_doubled and place > start + 1 and rest[:1] == "]" and rest[1:] not in ("(", "["):
            self.name_links += 1

    def _read_inline_target(self, start: int) -> tuple[str, int] | None:
        text = self._text
        if not text.startswith("(", start):
            return None
        found = read_target(text, GAP.match(text, start + 1).end())
        if not found:
            return None
        target, end = found
        gap = GAP.match(text, end).end()
        if gap > end and not text.startswith(")", gap):
            title_end = skip_title(text, gap)
            if not title_end:
                return None
            gap = GAP.match(text, title_end).end()
        return (target, gap + 1) if text.startswith(")", gap) else None


def read_tag_fields(text: str, start: int, fields: dict[str, str]) -> int:
    """Fill in the fields of an HTML tag, and return where it ends.

    It returns 0 if there's no whole tag here.
    """
    name = TAG_NAME.match(text, start + 1)
    if not name:
        return 0
    place = name.end()
    while True:
        gap = GAP.match(text, place).end()
        if ending := re.compile("/?>").match(text, gap):
            return ending.end()
        field = TAG_FIELD.match(text, gap) if gap > place else None
        if not field:
            return 0
        place = field.end()
        value = ""
        equals = GAP.match(text, place).end()
        if text.startswith("=", equals):
            found = TAG_VALUE.match(text, GAP.match(text, equals + 1).end())
            if not found:
                return 0
            value, place = found[0], found.end()
            if value[0] in "\"'":
                value = value[1:-1]
        fields.setdefault(field[0].lower(), html.unescape(value))


# Section names

CODE = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)", re.DOTALL)
IMAGE = re.compile(r"!\[[^\]]*\](?:\([^)]*\)|\[[^\]]*\])")
LINK = re.compile(r"\[([^\]]*)\](?:\([^()]*(?:\([^()]*\)[^()]*)*\)|\[[^\]]*\])")
STARS = re.compile(r"(\*{1,3}|~~)(?=\S)(.+?)(?<=\S)\1")
UNDERSCORES = re.compile(r"(?<!\w)(_{1,3})(?=\S)(.+?)(?<=\S)\1(?!\w)")


def read_words(heading: str) -> str:
    """Return the text of a heading as a reader sees it."""
    code: list[str] = []

    def keep_code(match: re.Match) -> str:
        code.append(match[2].strip())
        return f"\0{len(code) - 1}\0"

    # Nobody writes a longer one, and this keeps odd files quick.
    heading = heading[:500].replace("\0", "")
    if not re.search(r"[\\`*_~<\[&]", heading):
        return heading
    text = CODE.sub(keep_code, heading)
    text = LINK.sub(r"\1", IMAGE.sub("", text))
    text = UNDERSCORES.sub(r"\2", STARS.sub(r"\2", TAG.sub("", text)))
    return re.sub("\0(\\d+)\0", lambda match: code[int(match[1])], unescape(text))


def is_kept_in_names(character: str) -> bool:
    """Return whether GitHub keeps a character in a section's name."""
    # The last two are invisible. Persian and Telugu need them.
    if character in " -\u200c\u200d":
        return True
    kind = unicodedata.category(character)
    return kind[0] in "LM" or kind in ("Nd", "Nl", "Pc")


def find_sections(page: Page) -> set[str]:
    """Return the names after "#" that lead to a place on a page."""
    names = set(page.marks)
    counts: dict[str, int] = {}
    for heading in page.headings:
        words = read_words(heading.text).lower()
        name = "".join(filter(is_kept_in_names, words)).replace(" ", "-")
        count = counts.get(name, 0)
        counts[name] = count + 1
        names.add(f"{name}-{count}" if count else name)
    return names


# Links between files

LINES = re.compile(r"L(\d{1,9})(?:-L(\d{1,9}))?")
WEB = re.compile(r"[A-Za-z][A-Za-z0-9+.-]*:|//")
ONE_COMPUTER = re.compile(r"file:|[A-Za-z]:[\\/]|\\\\", re.IGNORECASE)


def join_path(page: str, address: str) -> str:
    """Return where an address on a page leads, from the top.

    The path is empty if it leads outside the workspace.
    """
    start = "" if address.startswith("/") else posixpath.dirname(page)
    path = posixpath.normpath(posixpath.join(start, address.lstrip("/")))
    return "" if path == ".." or path.startswith("../") else path


def find_place(page: str, link: Link) -> str:
    """Return the path from the top that a link leads to.

    A folder ends with a slash if the link does. The path is empty if
    the link leads to the web, outside the workspace, or nowhere.
    """
    target = link.target
    if link.kind != "link" or not target or ONE_COMPUTER.match(target) or WEB.match(target):
        return ""
    address = unquote(target.partition("#")[0].partition("?")[0])
    if not address:
        return page
    path = join_path(page, address)
    return f"{path}/" if path and address.endswith("/") else path


class Result(NamedTuple):
    """Where one link leads.

    The state is "ok", "broken", "missing", or a reason why the link
    wasn't checked. A missing file may turn out to be one git ignores.
    """

    page: str
    link: Link
    state: str
    leads_to: str | None = None
    section: str | None = None
    problem: str = ""


class LinkChecker:
    """Reads the pages of a workspace, and follows their links."""

    def __init__(self, workspace: Workspace) -> None:
        """Read every page. Only what's needed later stays in memory."""
        self.findings: list[Finding] = []
        self.pages = 0
        self.name_links = 0
        self._workspace = workspace
        self._links: list[tuple[str, Link]] = []
        self._briefs: dict[str, Brief] = {}
        self._sections: dict[str, set[str] | None] = {}
        self._lengths: dict[str, int | None] = {}
        for path in workspace.markdown:
            if page := self._read_page(path):
                self.pages += 1
                self.name_links += page.name_links
                self._links += [(path, link) for link in page.links]
                for line, problem in page.problems:
                    self.findings.append(Finding("read", path, line, problem))
                if posixpath.basename(path) == BRIEF:
                    self._briefs[posixpath.dirname(path)] = read_brief(page)

    def check_links(self) -> list[Result]:
        """Return where every link leads, in the order of the files."""
        results = [self._follow(page, link) for page, link in self._links]
        missing = {result.leads_to for result in results if result.state == "missing"}
        ignored = self._workspace.find_ignored(missing)
        for place, result in enumerate(results):
            if result.state == "missing":
                state = "ignored" if result.leads_to.rstrip("/") in ignored else "broken"
                results[place] = result = result._replace(state=state)
            if result.state == "broken":
                finding = Finding("link", result.page, result.link.line, result.problem)
                self.findings.append(finding)
        return results

    def check_briefs(self) -> None:
        """Find what a stage reads although no earlier one writes it."""
        for folder, brief in self._briefs.items():
            flow, name = posixpath.split(folder)
            stage = STAGE.fullmatch(name)
            if not stage:
                continue
            earlier: list[str] = []
            later: list[str] = []
            names = set()
            for other_folder, other in self._briefs.items():
                other_flow, other_name = posixpath.split(other_folder)
                other_stage = STAGE.fullmatch(other_name)
                if other_stage and other_flow == flow:
                    names.add(other_name)
                    written = earlier if other_stage[1] < stage[1] else later
                    written += [path for _, path in other.writes]
            for line, path in brief.reads:
                if path.startswith("inputs/") or is_written(path, earlier):
                    continue
                first = path.partition("/")[0]
                if is_written(path, later):
                    message = "is written by this stage or a later one, so it isn't there yet."
                    message = f"`{path}` {message}"
                elif first in names:
                    message = f"`{path}` isn't something that {first} writes."
                    message += ' Name a file from its "Writes" section.'
                else:
                    message = f"no earlier stage writes `{path}`. If the file stays the same"
                    message += " from run to run, link to it instead."
                self.findings.append(Finding("path", f"{folder}/{BRIEF}", line, message))

    def _read_page(self, path: str) -> Page | None:
        try:
            page = read_page(self._workspace.read(path))
        except UnreadableError as error:
            self.findings.append(Finding("read", path, None, str(error)))
            self._sections[path] = None
            return None
        self._sections[path] = find_sections(page)
        return page

    def _follow(self, page: str, link: Link) -> Result:
        target = link.target
        shown = f"`{target}`" if len(target) <= 80 else f"`{target[:77]}...`"
        result = Result(page, link, "broken")
        if link.kind == "undefined":
            problem = (
                f"there is no line that starts with `[{target}]:`, so this link leads nowhere."
            )
            return result._replace(problem=problem)
        if not target:
            problem = "this link is empty. Say where it leads, or remove it."
            return result._replace(problem=problem)
        if ONE_COMPUTER.match(target):
            problem = f"{shown} only works on one computer. Use a path from this file."
            return result._replace(problem=problem)
        if link.kind == "web" or WEB.match(target):
            return result._replace(state="web")

        address, _, section = target.partition("#")
        address = unquote(address.partition("?")[0])
        result = result._replace(section=unquote(section) or None)
        if not address:
            return self._check_section(result._replace(leads_to=page), shown)
        path = join_path(page, address)
        if not path:
            problem = f"{shown} leads outside the workspace."
            problem += " Copy the file in, or link to a web page."
            return result._replace(problem=problem)

        state, found = self._workspace.locate(path) if path != "." else ("ok", ".")
        result = result._replace(leads_to=found)
        is_wrong_kind = address.endswith("/") and not (self._workspace.root / found).is_dir()
        if state == "missing" or (state == "ok" and is_wrong_kind):
            path += "/" if address.endswith("/") else ""
            problem = f"{shown} leads to nothing: there is no {path}."
            return result._replace(state="missing", leads_to=path, problem=problem)
        if state == "spelling":
            problem = f"{shown} is spelled differently from {found}."
            problem += " Capitals count on some computers."
            return result._replace(problem=problem)
        if state != "ok":
            return result._replace(state=state)
        return self._check_section(result, shown)

    def _check_section(self, result: Result, shown: str) -> Result:
        path, section = result.leads_to, result.section
        fine = result._replace(state="ok")
        if not section or not (self._workspace.root / path).is_file():
            return fine
        if is_markdown(path):
            if path not in self._sections:  # in a folder that was skipped
                self._read_page(path)
            names = self._sections[path]
            if names is None or section in names:
                return fine
        lines = LINES.fullmatch(section)
        if lines:
            first, last = int(lines[1]), int(lines[2] or lines[1])
            length = self._count_lines(path)
            if not 1 <= first <= last:
                problem = f"`#{section}` isn't a range of lines:"
                problem += " the first line comes first, as in `#L12-L14`."
                return result._replace(problem=problem)
            if length is not None and last > length:
                problem = f"{shown} goes past the end: {path} has {count(length, 'line')}."
                return result._replace(problem=problem)
        elif is_markdown(path):
            problem = f"{shown} leads to a section that isn't there:"
            problem += f" {path} has no heading for `#{section}`."
            return result._replace(problem=problem)
        return fine

    def _count_lines(self, path: str) -> int | None:
        if path not in self._lengths:
            try:
                text = self._workspace.read(path)
                self._lengths[path] = text.count("\n") + (not text.endswith("\n") and text != "")
            except UnreadableError as error:
                self.findings.append(Finding("read", path, None, str(error)))
                self._lengths[path] = None
        return self._lengths[path]


# Writing Markdown

# What Markdown would read as something else inside a table cell.
SPECIAL = re.compile(r"[\\`*\[\]<|]|(?<!\w)_|_(?!\w)|~(?=~)|(?<=~)~|&(?=#?\w+;)")
NOT_IN_A_LINK = re.compile(r"[\0-,/:-@\[-^`{-\x7f\s]")


def write_cell(text: str) -> str:
    """Return a text that Markdown shows as it is, in a table."""
    return SPECIAL.sub(lambda match: f"\\{match[0]}", text)


def write_target(name: str) -> str:
    """Return a file's name in a form that works in every link."""
    return NOT_IN_A_LINK.sub(
        lambda match: "".join(f"%{byte:02X}" for byte in match[0].encode()), name
    )


# Flows, stages and gates

BRIEF = "BRIEF.md"
STAGE = re.compile(r"(\d\d)-.+")
CHECKER = re.compile(r"Checker: *(person|script|model)[ .]*(?:\n|$)")


class Brief(NamedTuple):
    """The paths in `code` that a stage reads and writes."""

    reads: list[tuple[int, str]]
    writes: list[tuple[int, str]]


def read_brief(page: Page) -> Brief:
    """Return the paths in `code` under Reads and Writes."""
    reads, writes = (
        [
            (line, code[2].strip())
            for line, item in read_list(page, title)
            for code in CODE.finditer(LINK.sub("", item))
            if "/" in code[2]
        ]
        for title in ("Reads", "Writes")
    )
    return Brief(reads, writes)


def is_written(path: str, written: list[str]) -> bool:
    """Return whether one of the written paths covers this one."""
    return any(
        path == other
        or (other.endswith("/") and path.startswith(other))
        or (path.endswith("/") and other.startswith(path))
        for other in written
    )


def find_links(page: Page, title: str) -> list[Link]:
    """Return the links under "## title"."""
    start, end = 0, 0
    for heading in page.headings:
        if start and not end and heading.level <= 2:
            end = heading.line
        elif not start and heading.level == 2:
            name = read_words(heading.text).strip().lower()
            start = heading.line if name == title.lower() else 0
    end = end or len(page.lines) + 1
    return [link for link in page.links if start and start < link.line < end]


def read_checker(page: Page) -> str:
    """Return who checks at a gate, or an empty text if it's unclear."""
    items = read_list(page, "Gate")
    found = CHECKER.match(items[0][1]) if items else None
    return found[1] if found else ""


def find_flows(workspace: Workspace) -> dict[str, list[str]]:
    """Return the stages of every flow, by the path of its folder.

    A flow at the top of the workspace has an empty path. What's in
    `runs/` is work, not a flow.
    """
    stages: dict[str, list[str]] = {}
    files = set(workspace.files)
    for folder in workspace.folders:
        parent, name = posixpath.split(folder)
        if STAGE.fullmatch(name) and not f"{parent}/".startswith("runs/"):
            stages.setdefault(parent, []).append(name)
    return {
        flow: sorted(names)
        for flow, names in sorted(stages.items())
        if posixpath.basename(flow) == "flow"
        or any(posixpath.join(flow, name, BRIEF) in files for name in names)
    }


class Runs(NamedTuple):
    """The runs of a workspace, their stages, and which have files."""

    begun: list[str]
    not_begun: list[str]
    stages: dict[str, list[str]]
    with_files: set[tuple[str, str]]


def find_runs(workspace: Workspace) -> Runs:
    """Find every run, and which of its stages have files."""
    run_folders = sorted(
        folder for folder in workspace.folders if posixpath.dirname(folder) == "runs"
    )
    run_set = set(run_folders)
    children: dict[str, set[str]] = {folder: set() for folder in run_folders}
    folder_set = set(workspace.folders)
    file_set = set(workspace.files)
    with_files: set[tuple[str, str]] = set()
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
    not_begun: list[str] = []
    stages: dict[str, list[str]] = {}
    for folder in run_folders:
        direct = children[folder]
        if not direct:
            continue
        if direct == {"inputs"} and f"{folder}/inputs" in folder_set:
            not_begun.append(folder)
            continue
        begun.append(folder)
        stages[folder] = sorted(
            name for name in direct if STAGE.fullmatch(name) and f"{folder}/{name}" in folder_set
        )
    return Runs(begun, not_begun, stages, with_files)


class Verdict(NamedTuple):
    """What a gate decided: "pass", "fail" or "unclear"."""

    state: str
    reason: str = ""


def read_verdict(text: str) -> Verdict:
    """Read the first line of a verdict. Nothing else counts."""
    line = text.partition("\n")[0].rstrip()
    if line == "pass":
        return Verdict("pass")
    if line.startswith("fail: ") and (reason := line.removeprefix("fail: ").strip()):
        return Verdict("fail", reason)
    return Verdict("unclear")


# Run records and names

BIGGEST_INPUT = 16 * 1024 * 1024
HASH_CHUNK = 1024 * 1024
DATE_SLOP = 2
BAD_NAME_CHARS = {
    "<": "a less-than sign",
    ">": "a greater-than sign",
    ":": "a colon",
    '"': "a quotation mark",
    "/": "a slash",
    "\\": "a backslash",
    "|": "a vertical bar",
    "?": "a question mark",
    "*": "an asterisk",
}
RESERVED_NAMES = frozenset(
    {
        "CON",
        "PRN",
        "AUX",
        "NUL",
        *(f"COM{number}" for number in range(1, 10)),
        *(f"LPT{number}" for number in range(1, 10)),
    }
)
ISO_UTC = r"([0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z)"
HASH_RECORD = re.compile(r"sha256:([0-9a-f]{64})")
LARGE_RECORD = re.compile(rf"size:([0-9]+) modified:{ISO_UTC} \(over 16 MB\)")
FOLDER_RECORD = re.compile(r"files:([0-9]+) sha256:([0-9a-f]{64})")
HAND_FILE_RECORD = re.compile(rf"size:([0-9]+) modified:{ISO_UTC} \(no Python\)")
HAND_FOLDER_RECORD = re.compile(r"files:([0-9]+) \(no Python\)")
BAD_RECORD_MESSAGE = (
    'this doesn\'t say how the file was recorded. Write it as the format says, or "not recorded".'
)


class RecordedInput(NamedTuple):
    """One line of the Inputs table in a run record."""

    line: int
    path: str
    recorded: str


class RunRecord(NamedTuple):
    """What a run record holds, and any problems found reading it."""

    flow: str | None
    inputs: list[RecordedInput]
    problems: list[Finding]


def find_name_problem(name: str) -> str:
    """Say what Windows rejects in a name, or return empty text."""
    hint = "Pick one like 2027-01-studio-tour"
    if not name:
        return f"this name is empty. {hint}"
    if name in (".", ".."):
        return f"this name is reserved. {hint}"
    for character in name:
        if character in BAD_NAME_CHARS:
            return f"this name contains {BAD_NAME_CHARS[character]}. {hint}"
        if unicodedata.category(character) == "Cc":
            return f"this name contains a control character. {hint}"
    if name.endswith("."):
        return f"this name ends in a dot. {hint}"
    if name.endswith(" "):
        return f"this name ends in a space. {hint}"
    stem = name.split(".", 1)[0].rstrip(" ").upper()
    if stem in RESERVED_NAMES:
        return f"this name is reserved on Windows. {hint}"
    return ""


def resolve_disk_path(workspace: Workspace, path: str) -> tuple[str, Path | None]:
    """Walk a relative path on disk without following shortcuts.

    The state is "file", "dir", "missing", "shortcut", "other" or
    "error".
    """
    cleaned = path.rstrip("/")
    if not cleaned or cleaned == ".":
        return "dir", workspace.root
    normalized = posixpath.normpath(cleaned)
    if normalized == ".." or normalized.startswith("../") or cleaned.startswith("/"):
        return "missing", None
    current = workspace.root
    for part in normalized.split("/"):
        current /= part
        try:
            if not os.path.lexists(current):
                return "missing", None
            if is_shortcut(current):
                return "shortcut", current
        except OSError:
            return "error", None
    try:
        details = current.lstat()
    except OSError:
        return "error", None
    if stat.S_ISDIR(details.st_mode):
        return "dir", current
    if stat.S_ISREG(details.st_mode):
        return "file", current
    return "other", current


def _format_mtime(mtime: float) -> str:
    """Return a file's modification time in UTC ISO format."""
    return datetime.fromtimestamp(int(mtime), tz=UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_mtime(stamp: str) -> int | None:
    """Return the whole-second timestamp for a UTC ISO date, or None."""
    try:
        return int(datetime.fromisoformat(stamp).timestamp())
    except ValueError:
        return None


def _hash_file(path: Path) -> str:
    """Return the SHA-256 hex digest of a file, read in pieces."""
    digest = hashlib.sha256()
    with path.open("rb") as file:
        while chunk := file.read(HASH_CHUNK):
            digest.update(chunk)
    return digest.hexdigest()


def walk_ordinary_files(folder: Path) -> list[tuple[str, Path, os.stat_result]]:
    """Return ordinary files below a folder, sorted by path."""
    found: list[tuple[str, Path, os.stat_result]] = []
    pending = [""]
    while pending:
        relative = pending.pop()
        with os.scandir(folder / relative) as entries:
            items = list(entries)
        for entry in items:
            entry_path = Path(entry.path)
            if is_shortcut(entry_path):
                continue
            child = f"{relative}{entry.name}"
            if entry.is_dir(follow_symlinks=False):
                if entry.name != ".git":
                    pending.append(f"{child}/")
            else:
                details = entry.stat(follow_symlinks=False)
                if stat.S_ISREG(details.st_mode):
                    found.append((child, entry_path, details))
    found.sort(key=lambda item: item[0])
    return found


def _failing_path(folder: Path, prefix: str, error: OSError) -> str:
    """Return the workspace path that failed during a folder walk."""
    if error.filename is not None:
        try:
            rel = Path(os.fsdecode(error.filename)).relative_to(folder).as_posix()
        except ValueError:
            pass
        else:
            if rel == ".":
                return prefix or "."
            return f"{prefix}/{rel}" if prefix else rel
    return prefix or "."


def _hash_folder(folder: Path, prefix: str) -> tuple[int, str]:
    """Return the file count and folder fingerprint of a folder."""
    try:
        files = walk_ordinary_files(folder)
    except OSError as error:
        rel = _failing_path(folder, prefix, error)
        message = f"this folder can't be opened: {error.strerror}."
        raise UnreadableError(message, rel) from error
    lines: list[str] = []
    for relative, path, details in files:
        if details.st_size > BIGGEST_INPUT:
            lines.append(f"{relative}\tsize:{details.st_size}\n")
        else:
            try:
                lines.append(f"{relative}\t{_hash_file(path)}\n")
            except OSError as error:
                full_rel = f"{prefix}/{relative}" if prefix else relative
                message = f"this file can't be opened: {error.strerror}."
                raise UnreadableError(message, full_rel) from error
    digest = hashlib.sha256("".join(lines).encode(errors="surrogateescape")).hexdigest()
    return len(files), digest


def _parse_recorded(recorded: str) -> tuple[str, tuple] | None:
    """Parse a Recorded as cell, or return None if it isn't valid."""
    if match := HASH_RECORD.fullmatch(recorded):
        return "hash", (match[1],)
    if match := FOLDER_RECORD.fullmatch(recorded):
        return "folder", (int(match[1]), match[2])
    if match := HAND_FOLDER_RECORD.fullmatch(recorded):
        return "hand_folder", (int(match[1]),)
    if match := LARGE_RECORD.fullmatch(recorded):
        stamp = _parse_mtime(match[2])
        return None if stamp is None else ("file_meta", (int(match[1]), stamp))
    if match := HAND_FILE_RECORD.fullmatch(recorded):
        stamp = _parse_mtime(match[2])
        return None if stamp is None else ("file_meta", (int(match[1]), stamp))
    return None


def record_input(workspace: Workspace, path: str) -> str:
    """Return the Recorded as text for a file or folder on disk."""
    state, full = resolve_disk_path(workspace, path)
    if state == "missing":
        raise UnreadableError("this file or folder isn't there.", path)
    if state == "shortcut":
        raise UnreadableError("this is a shortcut, so it wasn't read.", path)
    if state == "error" or full is None:
        raise UnreadableError("this file or folder can't be opened.", path)
    if state == "other":
        raise UnreadableError("this isn't an ordinary file or folder.", path)
    if state == "dir":
        number, digest = _hash_folder(full, path.rstrip("/"))
        return f"files:{number} sha256:{digest}"
    try:
        details = full.lstat()
        if details.st_size > BIGGEST_INPUT:
            stamp = _format_mtime(details.st_mtime)
            return f"size:{details.st_size} modified:{stamp} (over 16 MB)"
        return f"sha256:{_hash_file(full)}"
    except OSError as error:
        message = f"this file can't be opened: {error.strerror}."
        raise UnreadableError(message, path) from error


def compare_input(workspace: Workspace, path: str, recorded: str) -> str:
    """Compare a recorded input with what's on disk right now.

    Returns "same", "changed", "gone", "date" or "unknown".
    """
    text = recorded.strip()
    if text == "not recorded":
        return "unknown"
    parsed = _parse_recorded(text)
    if parsed is None:
        return "unknown"
    kind, values = parsed
    state, full = resolve_disk_path(workspace, path)
    if state == "missing":
        return "gone"
    if state in ("shortcut", "error", "other") or full is None:
        return "unknown"
    try:
        if kind in ("folder", "hand_folder"):
            if state != "dir":
                return "changed"
            if kind == "hand_folder":
                return "same" if len(walk_ordinary_files(full)) == values[0] else "changed"
            number, digest = _hash_folder(full, path.rstrip("/"))
            return "same" if (number, digest) == values else "changed"
        if state != "file":
            return "changed"
        if kind == "hash":
            return "same" if _hash_file(full) == values[0] else "changed"
        details = full.lstat()
        size, recorded_time = values
        if details.st_size != size:
            return "changed"
        # Some disks, such as USB sticks, round dates to two seconds.
        if abs(int(details.st_mtime) - recorded_time) > DATE_SLOP:
            return "date"
        return "same"
    except (OSError, UnreadableError):
        return "unknown"


def strip_outer_pipes(row: str) -> str:
    """Return a Markdown table row without its outer pipes."""
    stripped = row.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        slashes = len(stripped) - 1 - len(stripped[:-1].rstrip("\\"))
        if slashes % 2 == 0:
            stripped = stripped[:-1]
    return stripped


def _table_cells(row: str) -> list[str]:
    """Return the trimmed cells of a Markdown table row."""
    return [cell.strip() for cell in split_cells(strip_outer_pipes(row))]


def find_inputs_table(
    lines: list[str], headings: list[Heading]
) -> tuple[int, int, list[tuple[int, str]], tuple[int, str] | None]:
    """Locate the table under "## Inputs".

    Returns (start_line, last_line, data_rows, problem).
    """
    start, end = 0, 0
    for heading in headings:
        if start and not end and heading.level <= 2:
            end = heading.line
        elif not start and heading.level == 2:
            name = read_words(heading.text).strip().lower()
            start = heading.line if name == "inputs" else 0
    if not start:
        return 0, 0, [], (1, "there is no Inputs section here. Add `## Inputs` with a table.")
    end = end or len(lines) + 1
    header_line = 0
    number = start + 1
    while number < end:
        line = lines[number - 1]
        below = lines[number] if number < end - 1 else ""
        if not line.strip():
            number += 1
            continue
        if is_table_start(line, below):
            header_line = number
            last_line = number + 1
            rows: list[tuple[int, str]] = []
            row_number = number + 2
            while row_number < end:
                row = lines[row_number - 1]
                if not row.strip() or read_heading(row) or LIST_MARK.match(row):
                    break
                if is_dividing_line(row):
                    break
                rows.append((row_number, row))
                last_line = row_number
                row_number += 1
            return header_line, last_line, rows, None
        if line.lstrip().startswith("|"):
            problem = (
                number,
                "this table of inputs is broken. Start it with `| File | Recorded as |`"
                " and `|---|---|`.",
            )
            return 0, 0, [], problem
        number += 1
    problem = (start, "there is no table of inputs here. Add a table with File and Recorded as.")
    return 0, 0, [], problem


def _read_input_path(record_path: str, line: int, cell: str) -> tuple[str, str]:
    """Extract the workspace path from a table's File cell.

    Returns (path, problem).
    """
    reader = LinkReader(Block(line, cell, is_paragraph=False), {})
    reader.read()
    if reader.links:
        link = reader.links[0]
        place = find_place(record_path, link)
        if not place:
            return "", "this link doesn't lead to a file or folder in the workspace."
        return place, ""
    raw = cell.strip()
    if raw.startswith("`") and raw.endswith("`") and len(raw) >= 2:
        raw = raw[1:-1].strip()
    if not raw or raw.startswith("/") or ONE_COMPUTER.match(raw):
        return "", "this doesn't name a file or folder in the workspace."
    joined = join_path("", raw)
    if not joined:
        return "", "this leads outside the workspace."
    return (f"{joined}/" if raw.endswith("/") else joined), ""


def read_record(text: str, path: str = "run.md") -> RunRecord:
    """Return the flow, recorded inputs and problems of a run record."""
    normalized = text.removeprefix("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    header = read_header(normalized)
    problems = [Finding("header", path, line, message) for line, message in header.problems]
    raw_flow = header.fields.get("flow")
    if isinstance(raw_flow, str) and raw_flow.strip():
        flow: str | None = "" if raw_flow.strip() == "." else raw_flow.strip().strip("/")
    else:
        flow = None
    page = read_page(normalized)
    _, _, rows, table_problem = find_inputs_table(page.lines, page.headings)
    if table_problem:
        problems.append(Finding("run", path, table_problem[0], table_problem[1]))
        return RunRecord(flow, [], problems)
    inputs: list[RecordedInput] = []
    for line_number, row in rows:
        cells = _table_cells(row)
        if len(cells) != 2:
            message = "this row of the Inputs table is broken. Use `| File | Recorded as |`."
            problems.append(Finding("run", path, line_number, message))
            continue
        input_path, path_problem = _read_input_path(path, line_number, cells[0])
        if path_problem:
            problems.append(Finding("run", path, line_number, path_problem))
            continue
        recorded = cells[1].strip()
        if recorded != "not recorded" and _parse_recorded(recorded) is None:
            problems.append(Finding("run", path, line_number, BAD_RECORD_MESSAGE))
        inputs.append(RecordedInput(line_number, input_path, recorded))
    return RunRecord(flow, inputs, problems)


def choose_flow(record: RunRecord | None, flows: dict[str, list[str]]) -> tuple[str | None, str]:
    """Return the flow a run belongs to, or why nobody knows it.

    The reason is "", "missing" when run.md names an absent flow, or
    "unclear" when run.md names none and there isn't just one flow.
    """
    if record is not None and record.flow is not None:
        if record.flow in flows:
            return record.flow, ""
        return None, "missing"
    if len(flows) == 1:
        return next(iter(flows)), ""
    return None, "unclear"


# Reporting


def count(number: int, name: str) -> str:
    """Return a number with its noun, such as "2 links"."""
    return f"{number} {name}" if number == 1 else f"{number} {name}s"


def show(text: str) -> str:
    """Return a text from a file, safe to print on a screen.

    Some characters could clear the screen, or turn the text around.
    """
    return re.sub(
        "[\0-\x1f\x7f-\x9f\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069]",
        lambda match: f"\\u{ord(match[0]):04x}",
        text,
    )


class Report(NamedTuple):
    """What a tool found out."""

    tool: str
    checked: dict[str, int]  # how many, by a noun such as "file"
    findings: list[Finding]
    empty: str  # what's missing, if there was nothing to check
    notes: list[str]  # lines to print below the count
    more: dict  # fields of the tool's own, for the JSON


def print_report(report: Report, workspace: Workspace, arguments: argparse.Namespace) -> int:
    """Print what a tool found out, and return its exit code."""
    findings = sorted(
        {*workspace.findings, *report.findings},
        key=lambda finding: (finding.path, finding.line or 0, finding.rule, finding.message),
    )
    is_failure = bool(report.empty) and not getattr(arguments, "allow_empty", False)
    code = 1 if findings or is_failure else 0
    if arguments.json:
        result = {
            "tool": report.tool,
            "format": 1,
            "ok": not code,
            "checked": {f"{name}s": number for name, number in report.checked.items()},
            "findings": [finding._asdict() for finding in findings],
            "skipped": [skipped._asdict() for skipped in workspace.skipped],
            "notices": workspace.notices,
        }
        print(json.dumps(result | report.more, ensure_ascii=False, indent=2))
    else:
        for finding in findings:
            place = f"{finding.path}:{finding.line}" if finding.line else finding.path
            print(show(f"{place}: {finding.message}"))
        if findings:
            print()
        numbers = ", ".join(count(number, name) for name, number in report.checked.items())
        print(f"{count(len(findings), 'finding')}. Checked {numbers}.")
        for line in [*report.notes, *describe_skipped(workspace.skipped)]:
            print(show(line))
        for notice in workspace.notices:
            print(show(f"Note: {notice}."))
    if is_failure:
        message = f"{workspace.name}: {report.empty}, so nothing was checked"
        print(show(message), file=sys.stderr)
    return code


def describe_skipped(skipped: list[Skipped]) -> list[str]:
    """Return a line for each reason why something was skipped."""
    paths: dict[str, list[str]] = {}
    for item in skipped:
        paths.setdefault(item.reason, []).append(item.path)
    lines = []
    for reason, names in sorted(paths.items()):
        more = len(names) - NAMES_SHOWN
        ending = f" and {more} more" if more > 0 else ""
        lines.append(f"Skipped ({reason}): {', '.join(names[:NAMES_SHOWN])}{ending}.")
    return lines
