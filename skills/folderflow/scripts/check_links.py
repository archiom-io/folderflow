"""Check that every link in a workspace leads somewhere (FSD-003).

It reads the Markdown files, and changes nothing. It never uses the
network, so it only counts links to web pages.
"""

import argparse
import json
import posixpath
import re
from collections import Counter
from pathlib import Path
from typing import NamedTuple
from urllib.parse import unquote

from _common import (
    CODE,
    LINK,
    Finding,
    Link,
    Page,
    Report,
    UnreadableError,
    Workspace,
    build_parser,
    count,
    find_sections,
    is_markdown,
    open_workspace,
    print_report,
    read_list,
    read_page,
    run,
    write_text,
)

BRIEF = "BRIEF.md"
STAGE = re.compile(r"(\d\d)-.+")
LINES = re.compile(r"L(\d{1,9})(?:-L(\d{1,9}))?")
WEB = re.compile(r"[A-Za-z][A-Za-z0-9+.-]*:|//")
ONE_COMPUTER = re.compile(r"file:|[A-Za-z]:[\\/]|\\\\", re.IGNORECASE)
# How a file from --graph starts, and nothing else does.
GRAPH_START = '{\n "tool": "check_links",\n "format": 1,\n "files": ['

# What we say about links that weren't checked: for one, and for more.
NOT_CHECKED = {
    "web": (
        "web link. The tools never use the network",
        "web links. The tools never use the network",
    ),
    "ignored": ("link to a file that git ignores", "links to files that git ignores"),
    "shortcut": (
        "link through a shortcut that leads outside the workspace",
        "links through shortcuts that lead outside the workspace",
    ),
    "name": (
        "link written as [[name]]. Only some apps understand it",
        "links written as [[name]]. Only some apps understand them",
    ),
}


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


class Brief(NamedTuple):
    """The paths in `code` that a stage reads and writes."""

    reads: list[tuple[int, str]]
    writes: list[tuple[int, str]]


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
        start = "" if address.startswith("/") else posixpath.dirname(page)
        path = posixpath.normpath(posixpath.join(start, address.lstrip("/")))
        if path == ".." or path.startswith("../"):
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


def find_graph_place(parser: argparse.ArgumentParser, workspace: Workspace, name: str) -> Path:
    """Return where to write the link graph, or stop if we may not."""
    place = (workspace.root / name).resolve()
    if not workspace.contains(place) or place == workspace.root:
        parser.error(f"--graph {name}: the file has to be inside the workspace")
    if ".git" in place.relative_to(workspace.root).parts:
        parser.error(f"--graph {name}: this folder belongs to git")
    if not place.parent.is_dir():
        parser.error(f"--graph {name}: there is no such folder to write it in")
    if place.exists() and not is_graph(place):
        parser.error(f"--graph {name}: this file exists, and check_links didn't make it")
    return place


def is_graph(path: Path) -> bool:
    """Return whether this tool wrote a file."""
    if not path.is_file():
        return False
    start = GRAPH_START.encode()
    with path.open("rb") as file:
        return file.read(len(start)) == start


def build_graph(workspace: Workspace, results: list[Result], graph: str) -> str:
    """Return every file and every link, as JSON."""
    states = {"ok": "ok", "broken": "broken", "web": "web"}
    result = {
        "tool": "check_links",
        "format": 1,
        "files": [
            {"path": path, "bytes": (workspace.root / path).lstat().st_size}
            for path in workspace.files
            if path != graph
        ],
        "links": [
            {
                "from": result.page,
                "line": result.link.line,
                "text": result.link.text,
                "target": result.link.target,
                "leads_to": result.leads_to,
                "section": result.section,
                "state": states.get(result.state, "not checked"),
            }
            for result in results
        ],
    }
    return json.dumps(result, ensure_ascii=False, indent=1) + "\n"


def describe_unchecked(unchecked: dict[str, int]) -> list[str]:
    """Return a line for each kind of link that wasn't checked."""
    return [
        f"Not checked: {number} {NOT_CHECKED[kind][number > 1]}."
        for kind, number in unchecked.items()
        if number
    ]


def main(argv: list[str] | None = None) -> int:
    """Check the links, and print what's wrong with them."""
    parser = build_parser(
        "check_links", "Check that every link in a workspace's Markdown files leads somewhere."
    )
    parser.add_argument(
        "--graph", metavar="FILE", help="write every link to this JSON file in the workspace"
    )
    arguments = parser.parse_args(argv)
    workspace = open_workspace(parser, arguments)
    graph = None
    if arguments.graph is not None:
        graph = find_graph_place(parser, workspace, arguments.graph)

    checker = LinkChecker(workspace)
    results = checker.check_links()
    checker.check_briefs()
    if graph:
        name = graph.relative_to(workspace.root).as_posix()
        try:
            write_text(graph, build_graph(workspace, results, name))
        except OSError as error:
            parser.error(f"--graph {arguments.graph}: it can't be written: {error.strerror}")
        workspace.notices.append(f"wrote {name}, with {count(len(results), 'link')}")

    states = Counter(result.state for result in results)
    unchecked = {kind: states[kind] for kind in ("web", "ignored", "shortcut")}
    unchecked["name"] = checker.name_links
    report = Report(
        tool="check_links",
        checked={"file": checker.pages, "link": states["ok"] + states["broken"]},
        findings=checker.findings,
        empty="" if workspace.markdown else "no Markdown files",
        notes=describe_unchecked(unchecked),
        more={"not_checked": unchecked},
    )
    return print_report(report, workspace, arguments)


if __name__ == "__main__":
    run(main)
