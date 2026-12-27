"""Show where every run in a workspace stands (FSD-007).

This tool decides from files, briefs, run records and verdicts only. It
changes nothing.
"""

import posixpath
from typing import NamedTuple

from _common import (
    BRIEF,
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
    open_workspace,
    print_report,
    read_checker,
    read_page,
    read_record,
    read_verdict,
    run,
    show,
)

CHANGE_TEXT = {
    "changed": "{path} has changed.",
    "gone": "{path} is gone.",
    "date": "{path} has another date, but the same size.",
    "unknown": "{path}: nothing was recorded to compare it with.",
}


class StageStatus(NamedTuple):
    """Where one stage of a run stands."""

    name: str
    state: str
    reason: str | None
    checker: str | None


class RunStatus(NamedTuple):
    """Where one run stands, with any input changes."""

    run: str
    flow: str | None
    state: str
    at: str | None
    stages: list[StageStatus]
    changes: list[tuple[str, str]] | None
    missing_record_reason: str
    change_lines: list[str]


def find_runs(workspace: Workspace) -> tuple[list[str], list[str]]:
    """Return begun runs and runs that only hold inputs/."""
    run_folders = sorted(
        folder for folder in workspace.folders if posixpath.dirname(folder) == "runs"
    )
    begun: list[str] = []
    not_begun: list[str] = []
    entries = (*workspace.files, *workspace.folders)
    folder_set = set(workspace.folders)
    for folder in run_folders:
        prefix = f"{folder}/"
        children = {
            path[len(prefix) :].split("/", 1)[0] for path in entries if path.startswith(prefix)
        }
        if not children:
            continue
        if children == {"inputs"} and f"{folder}/inputs" in folder_set:
            not_begun.append(folder)
        else:
            begun.append(folder)
    return begun, not_begun


def is_in_write_scope(path: str, write_places: list[str]) -> bool:
    """Return whether a path is in, or is, a flow's write place."""
    cleaned = path.rstrip("/")
    for place in write_places:
        scope = place.rstrip("/")
        if not scope or scope == ".":
            continue
        if cleaned == scope or cleaned.startswith(f"{scope}/"):
            return True
    return False


class StatusReader:
    """Reads briefs, runs and verdicts, and remembers what it found."""

    def __init__(self, workspace: Workspace) -> None:
        """Get ready to read runs in one workspace."""
        self._workspace = workspace
        self._files = set(workspace.files)
        self._folders = set(workspace.folders)
        self._flows = find_flows(workspace)
        self._briefs: dict[str, Page | None] = {}
        self.findings: list[Finding] = []

    def _read_brief(self, brief_path: str) -> Page | None:
        if brief_path not in self._briefs:
            if brief_path not in self._files:
                self._briefs[brief_path] = None
            else:
                try:
                    self._briefs[brief_path] = read_page(self._workspace.read(brief_path))
                except UnreadableError as error:
                    self.findings.append(Finding("read", brief_path, None, str(error)))
                    self._briefs[brief_path] = None
        return self._briefs[brief_path]

    def _write_places(self, flow: str | None) -> list[str]:
        if flow is None or flow not in self._flows:
            return []
        places: list[str] = []
        for stage in self._flows[flow]:
            brief_path = posixpath.join(flow, stage, BRIEF)
            page = self._read_brief(brief_path)
            if page is None:
                continue
            for title in ("Writes", "Write scope"):
                for link in find_links(page, title):
                    place = find_place(brief_path, link)
                    if place and place != brief_path:
                        places.append(place)
        return places

    def _read_run_record(self, run_folder: str) -> tuple[RunRecord | None, str]:
        record_path = f"{run_folder}/run.md"
        if record_path not in self._files:
            return None, "it has no run.md"
        try:
            text = self._workspace.read(record_path)
        except UnreadableError as error:
            self.findings.append(Finding("read", record_path, None, str(error)))
            return None, "its run.md can't be read"
        record = read_record(text, record_path)
        self.findings.extend(record.problems)
        return record, ""

    def _choose_flow(self, run_folder: str, record: RunRecord | None) -> str | None:
        if record is not None and record.flow is not None:
            if record.flow in self._flows:
                return record.flow
            shown = record.flow or "."
            message = f"this run belongs to {shown}, and there is no such flow."
            self.findings.append(Finding("run", f"{run_folder}/run.md", None, message))
            return None
        if len(self._flows) == 1:
            return next(iter(self._flows))
        message = "nothing says which flow this run belongs to. Add `flow:` to its run.md."
        self.findings.append(Finding("run", run_folder, None, message))
        return None

    def _stage_status(
        self, run_folder: str, flow: str | None, stage: str, *, before_passed: bool
    ) -> StageStatus:
        stage_dir = f"{run_folder}/{stage}"
        verdict_path = f"{stage_dir}/verdict.md"
        if verdict_path in self._files:
            try:
                text = self._workspace.read(verdict_path)
            except UnreadableError as error:
                self.findings.append(Finding("verdict", verdict_path, None, str(error)))
                return StageStatus(stage, "unclear", None, None)
            verdict = read_verdict(text)
            if verdict.state == "pass":
                return StageStatus(stage, "passed", None, None)
            if verdict.state == "fail":
                return StageStatus(stage, "failed", verdict.reason, None)
            message = (
                "the first line has to be `pass` or `fail: ` and the reason, and nothing else."
            )
            self.findings.append(Finding("verdict", verdict_path, 1, message))
            return StageStatus(stage, "unclear", None, None)
        prefix = f"{stage_dir}/"
        if any(path.startswith(prefix) for path in self._files):
            checker = ""
            if flow is not None and flow in self._flows:
                page = self._read_brief(posixpath.join(flow, stage, BRIEF))
                if page is not None:
                    checker = read_checker(page)
            return StageStatus(stage, "waiting", None, checker or None)
        if before_passed:
            return StageStatus(stage, "next", None, None)
        return StageStatus(stage, "not started", None, None)

    def _compare_inputs(
        self, record: RunRecord, write_places: list[str]
    ) -> tuple[list[tuple[str, str]], list[str]]:
        invalid_lines = {finding.line for finding in record.problems if finding.rule == "run"}
        found: list[tuple[str, str, str]] = []
        for item in record.inputs:
            if item.line in invalid_lines:
                continue
            if is_in_write_scope(item.path, write_places):
                continue
            if item.recorded == "not recorded":
                text = CHANGE_TEXT["unknown"].format(path=item.path)
                found.append((item.path, "unknown", text))
                continue
            change = compare_input(self._workspace, item.path, item.recorded)
            if change == "same":
                continue
            if change == "unknown":
                text = f"{item.path} couldn't be compared."
            else:
                text = CHANGE_TEXT[change].format(path=item.path)
            found.append((item.path, change, text))
        found.sort(key=lambda entry: entry[0])
        return [(path, change) for path, change, _ in found], [text for _, _, text in found]

    def read_run(self, run_folder: str) -> RunStatus:
        """Return the status of one run."""
        record, missing_reason = self._read_run_record(run_folder)
        flow = self._choose_flow(run_folder, record)
        prefix = f"{run_folder}/"
        run_stages = {
            name
            for folder in self._folders
            if folder.startswith(prefix) and "/" not in folder[len(prefix) :]
            for name in [folder[len(prefix) :]]
            if STAGE.fullmatch(name)
        }
        flow_stages = set(self._flows[flow]) if flow is not None and flow in self._flows else set()
        stage_names = sorted(flow_stages | run_stages)

        stages: list[StageStatus] = []
        before_passed = True
        for name in stage_names:
            stage = self._stage_status(run_folder, flow, name, before_passed=before_passed)
            stages.append(stage)
            if stage.state != "passed":
                before_passed = False

        run_state, at = "finished", None
        for stage in stages:
            if stage.state != "passed":
                at = stage.name
                if stage.state in ("failed", "unclear"):
                    run_state = "stopped"
                elif stage.state == "waiting":
                    run_state = "waiting"
                else:
                    run_state = "next"
                break

        if record is None:
            changes = None
            change_lines: list[str] = []
        else:
            write_places = self._write_places(flow)
            changes, change_lines = self._compare_inputs(record, write_places)

        return RunStatus(
            run_folder, flow, run_state, at, stages, changes, missing_reason, change_lines
        )


def format_run_status(status: RunStatus) -> list[str]:
    """Return the plain-text lines for one run."""
    if status.state == "finished":
        headline = f"{status.run}: finished"
    elif status.state == "stopped":
        headline = f"{status.run}: stopped at {status.at}"
    elif status.state == "waiting":
        headline = f"{status.run}: waiting at {status.at}"
    else:
        headline = f"{status.run}: next is {status.at}"
    lines = [show(headline)]
    for stage in status.stages:
        if stage.state == "failed":
            detail = f"failed: {stage.reason}"
        elif stage.state == "waiting":
            detail = f"waiting for a {stage.checker}" if stage.checker else "waiting for its check"
        else:
            detail = stage.state
        lines.append(show(f"  {stage.name}: {detail}"))
    if status.changes is None:
        lines.append(show(f"  Its inputs are unknown, because {status.missing_record_reason}."))
    elif status.change_lines:
        lines.append("  Since this run began:")
        for line in status.change_lines:
            lines.append(show(f"    {line}"))
    return lines


def status_to_json(status: RunStatus) -> dict:
    """Return the JSON object for one run."""
    return {
        "run": status.run,
        "flow": status.flow,
        "state": status.state,
        "at": status.at,
        "stages": [stage._asdict() for stage in status.stages],
        "changes": (
            None
            if status.changes is None
            else [{"path": path, "change": change} for path, change in status.changes]
        ),
    }


def main(argv: list[str] | None = None) -> int:
    """Show where every run stands, and print the report."""
    parser = build_parser("status", "Show where every run stands.")
    arguments = parser.parse_args(argv)
    workspace = open_workspace(parser, arguments)
    workspace.skip_inner_workspaces()

    begun, not_begun = find_runs(workspace)
    reader = StatusReader(workspace)
    statuses = [reader.read_run(run_folder) for run_folder in begun]
    if statuses and not arguments.json:
        for status in statuses:
            print(*format_run_status(status), sep="\n", end="\n\n")
    notes = [f"Not begun yet: {', '.join(not_begun)}."] if not_begun else []
    report = Report(
        tool="status",
        checked={"run": len(statuses)},
        findings=reader.findings,
        empty="" if statuses else "no runs",
        notes=notes,
        more={"runs": [status_to_json(status) for status in statuses]},
    )
    return print_report(report, workspace, arguments)


if __name__ == "__main__":
    run(main)
