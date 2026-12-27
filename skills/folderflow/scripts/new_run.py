"""Make the folder for a run, and record what goes in (FSD-007).

This tool creates `runs/NAME/` with an `inputs/` folder and a `run.md`
record, or adds `--input` entries to an existing run's record.
"""

import argparse
import json
import os
import posixpath
import re
from datetime import date
from pathlib import Path
from typing import NamedTuple
from urllib.parse import unquote

from _common import (
    BRIEF,
    ONE_COMPUTER,
    WEB,
    Finding,
    Page,
    Skipped,
    UnreadableError,
    Workspace,
    build_parser,
    count,
    describe_skipped,
    find_flows,
    find_inputs_table,
    find_links,
    find_name_problem,
    fold,
    is_shortcut,
    join_path,
    open_workspace,
    read_page,
    read_record,
    read_value,
    record_input,
    resolve_disk_path,
    run,
    show,
    walk_ordinary_files,
    write_cell,
    write_target,
    write_text,
)

RAW_LINE = re.compile(r"[^\r\n]*(?:\r\n|\r|\n)")


class RunResult(NamedTuple):
    """What new_run.py did, ready to print once at the end."""

    line: str
    run_folder: str
    next_brief: str | None
    added: int
    checked_inputs: int
    findings: list[Finding]


def make_link_target(run_folder: str, path: str) -> str:
    """Return a relative Markdown link target from run.md to path."""
    is_folder = path.endswith("/")
    relative = posixpath.relpath(path.rstrip("/"), run_folder)
    encoded = "/".join(write_target(part) for part in relative.split("/"))
    return f"{encoded}/" if is_folder else encoded


def format_record_row(run_folder: str, path: str, recorded: str) -> str:
    """Return one Markdown row for the Inputs table."""
    target = make_link_target(run_folder, path)
    return f"| [{write_cell(path)}]({target}) | {recorded} |"


def format_header_value(value: str) -> str:
    """Return a YAML header value, quoted if needed."""
    if not read_value(value)[1]:
        return value
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def build_run_record(name: str, flow: str, rows: list[tuple[str, str]]) -> str:
    """Return the full text of a new run.md file."""
    run_folder = f"runs/{name}"
    flow_value = format_header_value(flow or ".")
    started = date.today().isoformat()
    lines = [
        "---",
        f"flow: {flow_value}",
        f"started: {started}",
        "---",
        "",
        f"# {write_cell(name)}",
        "",
        "## Inputs",
        "",
        "| File | Recorded as |",
        "|---|---|",
    ]
    for path, recorded in rows:
        lines.append(format_record_row(run_folder, path, recorded))
    return "\n".join(lines) + "\n"


def split_raw_lines(text: str) -> list[str]:
    """Split text into lines while keeping each line's exact ending."""
    lines: list[str] = []
    position = 0
    for match in RAW_LINE.finditer(text):
        lines.append(match[0])
        position = match.end()
    if position < len(text):
        lines.append(text[position:])
    return lines


def insert_rows_into_record(
    raw_text: str, run_folder: str, new_rows: list[tuple[str, str]]
) -> tuple[str | None, list[Finding]]:
    """Insert new rows below the last line of the Inputs table."""
    record_path = f"{run_folder}/run.md"
    without_bom = raw_text.removeprefix("\ufeff")
    normalized = without_bom.replace("\r\n", "\n").replace("\r", "\n")
    page = read_page(normalized)
    _, last_line, _, problem = find_inputs_table(page.lines, page.headings)
    if problem:
        return None, [Finding("run", record_path, problem[0], problem[1])]
    raw_lines = split_raw_lines(raw_text)
    target_line = raw_lines[last_line - 1]
    if target_line.endswith("\r\n"):
        ending = "\r\n"
    elif target_line.endswith("\r"):
        ending = "\r"
    elif target_line.endswith("\n"):
        ending = "\n"
    else:
        ending = "\r\n" if "\r\n" in raw_text else "\n"
    prefix = "" if target_line.endswith(("\r", "\n")) else ending
    inserted = prefix + "".join(
        f"{format_record_row(run_folder, path, recorded)}{ending}" for path, recorded in new_rows
    )
    updated = "".join(raw_lines[:last_line]) + inserted + "".join(raw_lines[last_line:])
    return updated, []


def normalize_path(path: Path) -> Path:
    """Collapse dot segments in an absolute path."""
    parts: list[str] = []
    for part in path.parts:
        if part == "..":
            if len(parts) > 1:
                parts.pop()
        elif part != ".":
            parts.append(part)
    return Path(*parts)


def resolve_input_path(
    parser: argparse.ArgumentParser, workspace: Workspace, raw: str, run_name: str
) -> str:
    """Resolve one --input argument to a workspace path, or stop."""
    if not raw:
        parser.error(f"--input {raw}: there is no such file or folder")
    if Path(raw).is_absolute():
        normalized = normalize_path(Path(raw))
        relative: Path | None = None
        for root in (workspace.root, normalize_path(Path(workspace.name).absolute())):
            try:
                relative = normalized.relative_to(root)
                break
            except ValueError:
                continue
        if relative is None:
            parser.error(f"--input {raw}: this is outside the workspace. Copy it in first")
        path_text = relative.as_posix()
    else:
        path_text = posixpath.normpath(raw.replace("\\", "/"))
        if path_text == ".." or path_text.startswith("../"):
            parser.error(f"--input {raw}: this is outside the workspace. Copy it in first")
    if path_text == ".":
        parser.error(f"--input {raw}: this is the whole workspace. Name what the run needs")
    parts = path_text.rstrip("/").split("/")
    is_runs = parts == ["runs"]
    is_self = (
        parts[0] == "runs"
        and len(parts) >= 2
        and fold(parts[1]) == fold(run_name)
        and (len(parts) == 2 or (len(parts) == 3 and fold(parts[2]) == "run.md"))
    )
    if is_runs or is_self:
        parser.error(f"--input {raw}: a run can't record the runs folder or itself")
    kind, found = resolve_disk_path(workspace, path_text)
    if kind == "missing":
        parser.error(f"--input {raw}: there is no such file or folder")
    if kind == "error":
        parser.error(f"--input {raw}: this can't be opened")
    if kind == "shortcut" and found is not None:
        real = Path(os.path.realpath(found))
        if not workspace.contains(real):
            parser.error(f"--input {raw}: this is outside the workspace. Copy it in first")
        parser.error(f"--input {raw}: this is a shortcut, so it wasn't recorded.")
    if kind == "other":
        parser.error(f"--input {raw}: this isn't an ordinary file or folder")
    return f"{path_text}/" if kind == "dir" else path_text


def inspect_runs_folder(
    parser: argparse.ArgumentParser, workspace: Workspace, name: str
) -> tuple[str, Path]:
    """Check runs/ and runs/NAME on disk.

    Returns ("new" | "empty" | "existing", run_dir).
    """
    runs_dir = workspace.root / "runs"
    if os.path.lexists(runs_dir):
        try:
            runs_shortcut = is_shortcut(runs_dir)
        except OSError as error:
            parser.error(f"runs: this folder can't be opened: {error.strerror}")
        if runs_shortcut:
            parser.error("runs: this is a shortcut, not a folder")
        if not runs_dir.is_dir():
            parser.error("runs: this is a file, not a folder")
        try:
            entries = sorted(path.name for path in runs_dir.iterdir())
        except OSError as error:
            parser.error(f"runs: this folder can't be opened: {error.strerror}")
        for entry in entries:
            if fold(entry) == fold(name) and entry != name:
                parser.error(f"{name}: there is already a run called {entry}")
        run_dir = runs_dir / name
        if os.path.lexists(run_dir):
            try:
                run_shortcut = is_shortcut(run_dir)
            except OSError as error:
                parser.error(f"runs/{name}: this folder can't be opened: {error.strerror}")
            if run_shortcut:
                parser.error(f"{name}: this is a shortcut, not a folder")
            if not run_dir.is_dir():
                parser.error(f"{name}: this is a file, not a folder")
            try:
                children = sorted(path.name for path in run_dir.iterdir())
            except OSError as error:
                parser.error(f"runs/{name}: this folder can't be opened: {error.strerror}")
            if not children:
                return "empty", run_dir
            inputs_dir = run_dir / "inputs"
            if children == ["inputs"] and not is_shortcut(inputs_dir) and inputs_dir.is_dir():
                return "empty", run_dir
            return "existing", run_dir
    return "new", runs_dir / name


def find_runnable_flows(workspace: Workspace) -> dict[str, list[str]]:
    """Return flows that have at least one stage with a brief."""
    files = set(workspace.files)
    all_flows = find_flows(workspace)
    runnable: dict[str, list[str]] = {}
    for flow, stages in all_flows.items():
        briefs = [stage for stage in stages if posixpath.join(flow, stage, BRIEF) in files]
        if briefs:
            runnable[flow] = briefs
    return runnable


def choose_flow(
    parser: argparse.ArgumentParser,
    arguments: argparse.Namespace,
    runnable: dict[str, list[str]],
) -> str:
    """Return the flow to run, or stop with exit code 2."""
    if not runnable:
        parser.error(f"{arguments.folder}: there is no flow in this workspace")
    names = ", ".join(sorted(flow or "." for flow in runnable))
    if arguments.flow is not None:
        cleaned = arguments.flow.replace("\\", "/").strip("/")
        asked = "" if cleaned == "." else cleaned
        if asked not in runnable:
            parser.error(f"--flow {arguments.flow}: there is no such flow. There is: {names}")
        return asked
    if len(runnable) > 1:
        parser.error(f"there is more than one flow. Add --flow with one of: {names}")
    return next(iter(runnable))


def collect_new_run_inputs(
    workspace: Workspace,
    run_folder: str,
    flow: str,
    stages: list[str],
    extra_inputs: list[str],
) -> tuple[list[str], list[Finding]]:
    """Collect inputs in spec order and check every link under Reads."""
    ordered: list[str] = []
    seen: set[str] = set()
    findings: list[Finding] = []

    def add(path: str) -> None:
        if path not in seen:
            seen.add(path)
            ordered.append(path)

    briefs: list[tuple[str, Page]] = []
    for stage in stages:
        brief_path = posixpath.join(flow, stage, BRIEF)
        add(brief_path)
        try:
            text = workspace.read(brief_path)
        except UnreadableError as error:
            findings.append(Finding("read", brief_path, None, str(error)))
            continue
        page = read_page(text)
        for line, problem in page.problems:
            findings.append(Finding("read", brief_path, line, problem))
        briefs.append((brief_path, page))

    for brief_path, page in briefs:
        for link in find_links(page, "Reads"):
            if link.kind == "web" or (
                WEB.match(link.target) and not ONE_COMPUTER.match(link.target)
            ):
                continue
            if link.kind == "undefined":
                message = f"this stage reads {link.target}, which isn't there. Fix that first."
                findings.append(Finding("read", brief_path, link.line, message))
                continue
            if not link.target:
                message = "this stage has an empty link under Reads. Fix that first."
                findings.append(Finding("read", brief_path, link.line, message))
                continue
            if ONE_COMPUTER.match(link.target):
                message = f"this stage reads {link.target}, which isn't there. Fix that first."
                findings.append(Finding("read", brief_path, link.line, message))
                continue
            address = unquote(link.target.partition("#")[0].partition("?")[0])
            if not address:
                continue
            place = join_path(brief_path, address)
            if not place:
                message = f"this stage reads {address}, which isn't there. Fix that first."
                findings.append(Finding("read", brief_path, link.line, message))
                continue
            if place == brief_path:
                continue
            kind, _ = resolve_disk_path(workspace, place)
            if kind in ("missing", "shortcut", "other", "error") or (
                address.endswith("/") and kind != "dir"
            ):
                message = f"this stage reads {place}, which isn't there. Fix that first."
                findings.append(Finding("read", brief_path, link.line, message))
                continue
            add(f"{place}/" if kind == "dir" else place)

    inputs_dir = workspace.root / run_folder / "inputs"
    if os.path.lexists(inputs_dir) and not is_shortcut(inputs_dir) and inputs_dir.is_dir():
        try:
            for relative, _, _ in walk_ordinary_files(inputs_dir):
                add(f"{run_folder}/inputs/{relative}")
        except OSError as error:
            message = f"this folder can't be opened: {error.strerror}."
            findings.append(Finding("read", f"{run_folder}/inputs", None, message))

    for path in extra_inputs:
        add(path)

    return ordered, findings


def record_paths(
    workspace: Workspace, paths: list[str]
) -> tuple[list[tuple[str, str]], list[Finding]]:
    """Record every path on disk and return rows and findings."""
    rows: list[tuple[str, str]] = []
    findings: list[Finding] = []
    for path in paths:
        try:
            path.encode()
        except UnicodeEncodeError:
            message = "this name can't be written as text. Rename the file."
            findings.append(Finding("read", path, None, message))
            continue
        try:
            recorded = record_input(workspace, path)
        except UnreadableError as error:
            findings.append(Finding("read", error.path or path, None, str(error)))
        else:
            rows.append((path, recorded))
    return rows, findings


def add_to_existing_run(
    parser: argparse.ArgumentParser,
    workspace: Workspace,
    name: str,
    run_dir: Path,
    extra_inputs: list[str],
) -> RunResult:
    """Add new --input rows to an existing run's run.md."""
    run_folder = f"runs/{name}"
    record_file = run_dir / "run.md"
    record_path = f"{run_folder}/run.md"
    checked = len(extra_inputs)
    if not os.path.lexists(record_file) or is_shortcut(record_file) or not record_file.is_file():
        parser.error(f"{name}: this run has no run.md to add to")
    try:
        raw_text = record_file.read_bytes().decode("utf-8")
    except OSError as error:
        message = f"this file can't be opened: {error.strerror}."
        finding = Finding("read", record_path, None, message)
        return RunResult("", run_folder, None, 0, checked, [finding])
    except UnicodeDecodeError:
        message = "this file isn't UTF-8 text. Save it again as UTF-8."
        finding = Finding("read", record_path, None, message)
        return RunResult("", run_folder, None, 0, checked, [finding])

    existing = read_record(raw_text.removeprefix("\ufeff"), record_path)
    existing_paths = {item.path for item in existing.inputs}
    to_add: list[str] = []
    seen: set[str] = set()
    for path in extra_inputs:
        if path not in existing_paths and path not in seen:
            seen.add(path)
            to_add.append(path)
    if not to_add:
        line = f"{record_path}: nothing added, because it's all there already."
        return RunResult(line, run_folder, None, 0, checked, [])
    new_rows, findings = record_paths(workspace, to_add)
    if findings:
        return RunResult("", run_folder, None, 0, checked, findings)
    updated, table_findings = insert_rows_into_record(raw_text, run_folder, new_rows)
    if table_findings or updated is None:
        return RunResult("", run_folder, None, 0, checked, table_findings)
    try:
        write_text(record_file, updated)
    except OSError as error:
        message = f"this file can't be written: {error.strerror}."
        finding = Finding("read", record_path, None, message)
        return RunResult("", run_folder, None, 0, checked, [finding])
    line = f"{record_path}: {count(len(new_rows), 'input')} added."
    return RunResult(line, run_folder, None, len(new_rows), checked, [])


def create_new_run(
    workspace: Workspace,
    name: str,
    run_dir: Path,
    flow: str,
    stages: list[str],
    extra_inputs: list[str],
) -> RunResult:
    """Create a new run folder and write its run.md record."""
    run_folder = f"runs/{name}"
    record_path = f"{run_folder}/run.md"
    next_brief = posixpath.join(flow, stages[0], BRIEF)
    paths, findings = collect_new_run_inputs(workspace, run_folder, flow, stages, extra_inputs)
    if findings:
        return RunResult("", run_folder, next_brief, 0, len(paths), findings)
    rows, record_findings = record_paths(workspace, paths)
    if record_findings:
        return RunResult("", run_folder, next_brief, 0, len(paths), record_findings)
    text = build_run_record(name, flow, rows)
    try:
        (run_dir / "inputs").mkdir(parents=True, exist_ok=True)
        write_text(run_dir / "run.md", text)
    except OSError as error:
        message = f"this file can't be written: {error.strerror}."
        finding = Finding("read", record_path, None, message)
        return RunResult("", run_folder, next_brief, 0, len(rows), [finding])
    line = f"Wrote {record_path}: {count(len(rows), 'input')}. Next: {next_brief}"
    return RunResult(line, run_folder, next_brief, len(rows), len(rows), [])


def print_result(
    arguments: argparse.Namespace,
    workspace: Workspace,
    outcome: RunResult,
    skipped: list[Skipped],
) -> int:
    """Print the result of new_run.py and return its exit code."""
    all_findings = sorted(
        {*workspace.findings, *outcome.findings},
        key=lambda finding: (finding.path, finding.line or 0, finding.rule, finding.message),
    )
    code = 1 if all_findings else 0
    if arguments.json:
        result = {
            "tool": "new_run",
            "format": 1,
            "ok": not code,
            "checked": {"inputs": outcome.checked_inputs},
            "findings": [finding._asdict() for finding in all_findings],
            "skipped": [item._asdict() for item in skipped],
            "notices": workspace.notices,
            "run": outcome.run_folder,
            "next": outcome.next_brief,
            "added": outcome.added,
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return code
    if all_findings:
        for finding in all_findings:
            place = f"{finding.path}:{finding.line}" if finding.line else finding.path
            print(show(f"{place}: {finding.message}"))
        print()
        checked = count(outcome.checked_inputs, "input")
        print(f"{count(len(all_findings), 'finding')}. Checked {checked}.")
    else:
        print(show(outcome.line))
    for skipped_line in describe_skipped(skipped):
        print(show(skipped_line))
    for notice in workspace.notices:
        print(show(f"Note: {notice}."))
    return code


def main(argv: list[str] | None = None) -> int:
    """Create a run folder and record, or add inputs to a run."""
    parser = build_parser(
        "new_run",
        "Make the folder for a run, and record what goes in.",
        allow_empty=False,
        include_templates=False,
    )
    parser.add_argument("name", help="the name of the run")
    parser.add_argument("--flow", metavar="FOLDER", help="which flow this run belongs to")
    parser.add_argument(
        "--input",
        dest="inputs",
        action="append",
        default=[],
        metavar="PATH",
        help="another file or folder to record",
    )
    arguments = parser.parse_args(argv)
    workspace = open_workspace(parser, arguments)
    workspace.skip_inner_workspaces()
    skipped = [item for item in workspace.skipped if item.reason != "a template folder"]

    problem = find_name_problem(arguments.name)
    if problem:
        parser.error(f"{arguments.name}: {problem}")
    state, run_dir = inspect_runs_folder(parser, workspace, arguments.name)

    if state == "existing":
        if arguments.flow is not None:
            parser.error("--flow: a run that has begun keeps its flow")
        if not arguments.inputs:
            parser.error(
                f"{arguments.name}: this run exists already."
                " Pick another name, or add files to it with --input"
            )
        extra = [
            resolve_input_path(parser, workspace, raw, arguments.name) for raw in arguments.inputs
        ]
        outcome = add_to_existing_run(parser, workspace, arguments.name, run_dir, extra)
    else:
        runnable = find_runnable_flows(workspace)
        flow = choose_flow(parser, arguments, runnable)
        extra = [
            resolve_input_path(parser, workspace, raw, arguments.name) for raw in arguments.inputs
        ]
        outcome = create_new_run(workspace, arguments.name, run_dir, flow, runnable[flow], extra)
    return print_result(arguments, workspace, outcome, skipped)


if __name__ == "__main__":
    run(main)
