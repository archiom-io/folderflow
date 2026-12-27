"""Check that every link in a workspace leads somewhere (FSD-003).

It reads the Markdown files, and changes nothing. It never uses the
network, so it only counts links to web pages.
"""

import argparse
import json
from collections import Counter
from pathlib import Path

from _common import (
    LinkChecker,
    Report,
    Result,
    Workspace,
    build_parser,
    count,
    open_workspace,
    print_report,
    run,
    write_text,
)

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
