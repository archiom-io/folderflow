"""Tests for showing where every run stands (FSD-007)."""

import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path

from helpers import (
    Result,
    git_repository,
    load_script,
    make_shortcut,
    run_main,
    write_files,
)

SCRIPTS = "skills/folderflow/scripts"
status = load_script(f"{SCRIPTS}/status.py")
new_run = load_script(f"{SCRIPTS}/new_run.py")
common = load_script(f"{SCRIPTS}/_common.py")

STUDIO_FLOW = {
    "flow/01-idea/BRIEF.md": "# Idea\n\n## Gate\n\n- Checker: person\n- Good.\n",
    "flow/02-script/BRIEF.md": "# Script\n\n## Gate\n\n- Checker: person\n- Good.\n",
    "flow/03-clip-notes/BRIEF.md": "# Notes\n\n## Gate\n\n- Checker: script\n- Good.\n",
    "flow/04-edit-plan/BRIEF.md": "# Plan\n\n## Gate\n\n- Checker: model\n- Good.\n",
    "flow/05-publish/BRIEF.md": "# Publish\n\n## Gate\n\n- Checker: person\n- Good.\n",
    "kit/voice.md": "Speak plainly.\n",
}


class StatusTest(unittest.TestCase):
    """A test with an empty workspace of its own."""

    def setUp(self) -> None:
        """Create a temporary workspace folder."""
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name).resolve()

    def check(self, *arguments: str) -> Result:
        """Run status.py on this workspace."""
        return run_main(status, self.folder, *arguments)


class States(StatusTest):
    """How stages and runs are reported."""

    def test_every_state_is_shown(self) -> None:
        """FSD-007.9, R6.02: Passed, failed, next and not started."""
        write_files(
            self.folder,
            STUDIO_FLOW
            | {
                "flow/01-idea/BRIEF.md": (
                    "# Idea\n\n## Reads\n\n- [Voice](../../kit/voice.md)\n\n"
                    "## Gate\n\n- Checker: person\n- Good.\n"
                ),
            },
        )
        self.assertEqual(run_main(new_run, self.folder, "2027-01-studio-tour").code, 0)
        write_files(
            self.folder,
            {
                "runs/2027-01-studio-tour/01-idea/verdict.md": "pass\n",
                "runs/2027-01-studio-tour/02-script/verdict.md": (
                    "fail: it takes eleven minutes to read aloud\n"
                ),
                "kit/voice.md": "Speak loudly.\n",
            },
        )
        result = self.check()
        expected = (
            "runs/2027-01-studio-tour: stopped at 02-script\n"
            "  01-idea: passed\n"
            "  02-script: failed: it takes eleven minutes to read aloud\n"
            "  03-clip-notes: not started\n"
            "  04-edit-plan: not started\n"
            "  05-publish: not started\n"
            "  Since this run began:\n"
            "    kit/voice.md has changed.\n"
            "\n"
            "0 findings. Checked 1 run.\n"
        )
        self.assertEqual(result, Result(0, expected, ""))

        write_files(
            self.folder,
            {
                "flow/01-find/BRIEF.md": "# Find\n",
                "flow/02-draft/BRIEF.md": "# Draft\n",
            },
        )
        fresh = self.folder / "fresh"
        write_files(
            fresh,
            {
                "flow/01-find/BRIEF.md": "# Find\n",
                "flow/02-draft/BRIEF.md": "# Draft\n",
            },
        )
        self.assertEqual(run_main(new_run, fresh, "2027-w02").code, 0)
        fresh_result = run_main(status, fresh)
        self.assertEqual(
            fresh_result,
            Result(
                0,
                "runs/2027-w02: next is 01-find\n"
                "  01-find: next\n"
                "  02-draft: not started\n"
                "\n"
                "0 findings. Checked 1 run.\n",
                "",
            ),
        )

    def test_a_waiting_stage_says_for_whom(self) -> None:
        """FSD-007.10, R6.02: Waiting names person, script or model."""
        write_files(
            self.folder,
            {
                "flow/01-a/BRIEF.md": "# A\n\n## Gate\n\n- Checker: person\n- Ok.\n",
                "flow/02-b/BRIEF.md": "# B\n\n## Gate\n\n- Checker: script\n- Ok.\n",
                "flow/03-c/BRIEF.md": "# C\n\n## Gate\n\n- Checker: model\n- Ok.\n",
                "flow/04-d/BRIEF.md": "# D\n",
                "runs/r1/01-a/out.md": "x\n",
                "runs/r1/02-b/out.md": "x\n",
                "runs/r1/03-c/out.md": "x\n",
                "runs/r1/04-d/out.md": "x\n",
            },
        )
        result = self.check()
        self.assertEqual(result.code, 0)
        self.assertIn("runs/r1: waiting at 01-a\n", result.output)
        self.assertIn("  01-a: waiting for a person\n", result.output)
        self.assertIn("  02-b: waiting for a script\n", result.output)
        self.assertIn("  03-c: waiting for a model\n", result.output)
        self.assertIn("  04-d: waiting for its check\n", result.output)
        data = json.loads(self.check("--json").output)
        checkers = [stage["checker"] for stage in data["runs"][0]["stages"]]
        self.assertEqual(checkers, ["person", "script", "model", None])

    def test_unclear_verdict_is_a_finding(self) -> None:
        """FSD-007.9, FSD-007.13, R6.02: Bad verdict exits 1."""
        write_files(
            self.folder,
            {
                "flow/01-a/BRIEF.md": "# A\n",
                "runs/r1/01-a/verdict.md": "maybe\n",
            },
        )
        result = self.check()
        self.assertEqual(result.code, 1)
        self.assertIn("runs/r1: stopped at 01-a\n", result.output)
        self.assertIn("  01-a: unclear\n", result.output)
        expected = (
            "runs/r1/01-a/verdict.md:1: the first line has to be `pass` or `fail: `"
            " and the reason, and nothing else."
        )
        self.assertIn(expected, result.output)
        data = json.loads(self.check("--json").output)
        self.assertEqual(data["findings"][0]["rule"], "verdict")

    def test_finished_and_removed_stage(self) -> None:
        """FSD-007.9, R6.02: Removed stage shows its verdict."""
        write_files(
            self.folder,
            {
                "flow/01-a/BRIEF.md": "# A\n",
                "runs/r1/01-a/verdict.md": "pass\n",
                "runs/r1/02-old/verdict.md": "pass\n",
            },
        )
        result = self.check()
        self.assertEqual(result.code, 0)
        self.assertIn("runs/r1: finished\n", result.output)
        self.assertIn("  02-old: passed\n", result.output)
        data = json.loads(self.check("--json").output)
        self.assertEqual(data["runs"][0]["state"], "finished")
        self.assertIsNone(data["runs"][0]["at"])

    def test_status_changes_nothing(self) -> None:
        """FSD-007.11, R6.02: Running status leaves files untouched."""
        write_files(
            self.folder,
            {
                "flow/01-a/BRIEF.md": "# A\n",
                "runs/r1/01-a/out.md": "hello\n",
            },
        )
        before = {
            path.relative_to(self.folder).as_posix(): path.read_bytes()
            for path in sorted(self.folder.rglob("*"))
            if path.is_file()
        }
        self.assertEqual(self.check().code, 0)
        after = {
            path.relative_to(self.folder).as_posix(): path.read_bytes()
            for path in sorted(self.folder.rglob("*"))
            if path.is_file()
        }
        self.assertEqual(after, before)

    def test_next_stage_after_pass_and_nested_folder(self) -> None:
        """FSD-007.9, R6.02: Pass sets next; skip subfolders."""
        write_files(
            self.folder,
            {
                "flow/01-a/BRIEF.md": "# A\n",
                "flow/02-b/BRIEF.md": "# B\n",
                "runs/r1/01-a/verdict.md": "pass\n",
                "runs/r1/01-a/notes/draft.md": "hi\n",
            },
        )
        result = self.check()
        self.assertEqual(result.code, 0)
        expected = (
            "runs/r1: next is 02-b\n"
            "  01-a: passed\n"
            "  02-b: next\n"
            "  Its inputs are unknown, because it has no run.md.\n"
            "\n"
            "0 findings. Checked 1 run.\n"
        )
        self.assertEqual(result.output, expected)


class InputChanges(StatusTest):
    """Detecting changed, gone, dated and unknown inputs."""

    def test_changed_inputs_are_named(self) -> None:
        """FSD-007.12, R6.03: Changed, gone, date and unknown shown."""
        write_files(
            self.folder,
            {
                "flow/01-a/BRIEF.md": "# A\n",
                "kit/gone.md": "bye\n",
                "kit/changed.md": "old\n",
                "kit/unknown.md": "x\n",
                "media/tour.mp4": "",
            },
        )
        large = self.folder / "media/tour.mp4"
        with large.open("wb") as file:
            file.truncate(common.BIGGEST_INPUT + 1)
        os.utime(large, (1_800_000_000, 1_800_000_000))
        hash_changed = hashlib.sha256(b"old\n").hexdigest()
        hash_gone = hashlib.sha256(b"bye\n").hexdigest()
        record = (
            "---\r\nflow: flow\r\nstarted: 2027-01-11\r\n---\r\n\r\n# r1\r\n\r\n"
            "## Inputs\r\n\r\n| File | Recorded as |\r\n|---|---|\r\n"
            f"| [kit/changed.md](../../kit/changed.md) | sha256:{hash_changed} |\r\n"
            f"| [kit/gone.md](../../kit/gone.md) | sha256:{hash_gone} |\r\n"
            "| [media/tour.mp4](../../media/tour.mp4) | "
            "size:16777217 modified:2027-01-15T08:00:00Z (over 16 MB) |\r\n"
            "| [kit/unknown.md](../../kit/unknown.md) | not recorded |\r\n"
        )
        (self.folder / "runs/r1").mkdir(parents=True)
        (self.folder / "runs/r1/run.md").write_bytes(record.encode())
        write_files(self.folder, {"kit/changed.md": "new\n"})
        (self.folder / "kit/gone.md").unlink()
        os.utime(large, (1_800_000_010, 1_800_000_010))
        result = self.check()
        self.assertEqual(result.code, 0)
        self.assertIn("  Since this run began:\n", result.output)
        self.assertIn("    kit/changed.md has changed.\n", result.output)
        self.assertIn("    kit/gone.md is gone.\n", result.output)
        self.assertIn(
            "    kit/unknown.md: nothing was recorded to compare it with.\n",
            result.output,
        )
        self.assertIn(
            "    media/tour.mp4 has another date, but the same size.\n",
            result.output,
        )

    def test_bad_recorded_text_is_a_finding(self) -> None:
        """FSD-007.12, FSD-007.13, R6.03: Bad cell is rule run."""
        write_files(
            self.folder,
            {
                "flow/01-a/BRIEF.md": "# A\n",
                "kit/a.md": "hi\n",
                "runs/r1/run.md": (
                    "---\nflow: flow\nstarted: 2027-01-11\n---\n\n# r1\n\n"
                    "## Inputs\n\n| File | Recorded as |\n|---|---|\n"
                    "| [kit/a.md](../../kit/a.md) | maybe |\r\n"
                ),
            },
        )
        result = self.check()
        self.assertEqual(result.code, 1)
        expected = (
            "runs/r1/run.md:12: this doesn't say how the file was recorded."
            ' Write it as the format says, or "not recorded".'
        )
        self.assertIn(expected, result.output)
        data = json.loads(self.check("--json").output)
        self.assertEqual(data["findings"][0]["rule"], "run")

    def test_the_flow_s_own_changes_are_left_out(self) -> None:
        """FSD-007.12, R6.03: Write scope places are skipped."""
        write_files(
            self.folder,
            {
                "flow/01-a/BRIEF.md": (
                    "# A\n\n## Writes\n\n- [Log](../../log.md)\n\n"
                    "## Write scope\n\n- [Clients](../../clients/)\n"
                ),
                "clients/acme.md": "old\n",
                "log.md": "old\n",
                "kit/voice.md": "old\n",
            },
        )
        result = run_main(
            new_run,
            self.folder,
            "r1",
            "--input",
            "clients/",
            "--input",
            "clients/acme.md",
            "--input",
            "log.md",
            "--input",
            "kit/voice.md",
        )
        self.assertEqual(result.code, 0, result.errors)
        write_files(
            self.folder,
            {
                "clients/acme.md": "new\n",
                "log.md": "new\n",
                "kit/voice.md": "new\n",
            },
        )
        out = self.check().output
        self.assertIn("    kit/voice.md has changed.\n", out)
        self.assertNotIn("clients", out)
        self.assertNotIn("log.md", out)

    def test_write_scope_keeps_root_and_brief(self) -> None:
        """FSD-007.12, R6.03: Root and brief stay checked."""
        write_files(
            self.folder,
            {
                "flow/01-a/BRIEF.md": (
                    "# A\n\n## Writes\n\n- [This brief](BRIEF.md)\n\n"
                    "## Write scope\n\n- [Root](../../)\n"
                ),
            },
        )
        result = run_main(new_run, self.folder, "r1")
        self.assertEqual(result.code, 0, result.errors)
        record = self.folder / "runs/r1/run.md"
        record.write_text(
            record.read_text(encoding="utf-8") + "| [.](../../) | not recorded |\n",
            encoding="utf-8",
            newline="\n",
        )
        brief = self.folder / "flow/01-a/BRIEF.md"
        brief.write_text(
            brief.read_text(encoding="utf-8") + "\nNote.\n",
            encoding="utf-8",
            newline="\n",
        )
        checked = self.check()
        self.assertEqual(checked.code, 0)
        self.assertIn("    ./: nothing was recorded to compare it with.\n", checked.output)
        self.assertIn("    flow/01-a/BRIEF.md has changed.\n", checked.output)
        data = json.loads(self.check("--json").output)
        self.assertEqual(
            data["runs"][0]["changes"],
            [
                {"path": "./", "change": "unknown"},
                {"path": "flow/01-a/BRIEF.md", "change": "changed"},
            ],
        )

    def test_changes_order_duplicates_and_bad_rows(self) -> None:
        """FSD-007.12, R6.03: Changes sorted, single, valid."""
        write_files(
            self.folder,
            {
                "flow/01-a/BRIEF.md": "# A\n",
                "kit/z.md": "old\n",
                "kit/a.md": "gone\n",
                "kit/u.md": "x\n",
                "kit/bad.md": "x\n",
            },
        )
        hash_z = hashlib.sha256(b"old\n").hexdigest()
        hash_a = hashlib.sha256(b"gone\n").hexdigest()
        write_files(
            self.folder,
            {
                "runs/r1/run.md": (
                    "---\nflow: flow\nstarted: 2027-01-11\n---\n\n# r1\n\n"
                    "## Inputs\n\n| File | Recorded as |\n|---|---|\n"
                    f"| [kit/z.md](../../kit/z.md) | sha256:{hash_z} |\n"
                    f"| [kit/a.md](../../kit/a.md) | sha256:{hash_a} |\n"
                    "| [kit/u.md](../../kit/u.md) | not recorded |\n"
                    "| [kit/bad.md](../../kit/bad.md) | maybe |\n"
                ),
            },
        )
        write_files(self.folder, {"kit/z.md": "new\n"})
        (self.folder / "kit/a.md").unlink()
        result = self.check()
        self.assertEqual(result.code, 1)
        expected = (
            "  Since this run began:\n"
            "    kit/a.md is gone.\n"
            "    kit/u.md: nothing was recorded to compare it with.\n"
            "    kit/z.md has changed.\n"
            "\n"
            "runs/r1/run.md:15:"
        )
        self.assertIn(expected, result.output)
        self.assertNotIn("couldn't be compared", result.output)
        data = json.loads(self.check("--json").output)
        self.assertEqual(
            data["runs"][0]["changes"],
            [
                {"path": "kit/a.md", "change": "gone"},
                {"path": "kit/u.md", "change": "unknown"},
                {"path": "kit/z.md", "change": "changed"},
            ],
        )

    def test_recorded_shortcut_says_cannot_compare(self) -> None:
        """FSD-007.12, R6.03: Shortcut cannot be compared."""
        write_files(
            self.folder,
            {
                "flow/01-a/BRIEF.md": "# A\n",
                "kit/target.md": "hello\n",
                "kit/file.md": "hello\n",
            },
        )
        digest = hashlib.sha256(b"hello\n").hexdigest()
        write_files(
            self.folder,
            {
                "runs/r1/run.md": (
                    "---\nflow: flow\nstarted: 2027-01-11\n---\n\n# r1\n\n"
                    "## Inputs\n\n| File | Recorded as |\n|---|---|\n"
                    f"| [kit/file.md](../../kit/file.md) | sha256:{digest} |\n"
                ),
            },
        )
        (self.folder / "kit/file.md").unlink()
        make_shortcut(self.folder / "kit/file.md", self.folder / "kit/target.md")
        result = self.check()
        self.assertEqual(result.code, 0)
        self.assertIn("    kit/file.md couldn't be compared.\n", result.output)
        self.assertNotIn("nothing was recorded", result.output)


class ErrorsAndEdgeCases(StatusTest):
    """Exit codes, missing records, flows and inner workspaces."""

    def test_a_failed_stage_is_no_error(self) -> None:
        """FSD-007.13, R6.02: Failed or waiting stage exits with 0."""
        write_files(
            self.folder,
            {
                "flow/01-a/BRIEF.md": "# A\n",
                "runs/r1/01-a/verdict.md": "fail: missing source\n",
            },
        )
        self.assertEqual(self.check().code, 0)

    def test_no_runs_is_a_failure(self) -> None:
        """FSD-007.13, R6.02: Zero runs exits 1 unless allowed."""
        write_files(
            self.folder,
            {"flow/01-a/BRIEF.md": "# A\n", "runs/draft/inputs/a.md": "a\n"},
        )
        result = self.check()
        self.assertEqual(result.code, 1)
        self.assertIn("0 findings. Checked 0 runs.\n", result.output)
        self.assertIn("Not begun yet: runs/draft.\n", result.output)
        self.assertIn(f"{self.folder}: no runs, so nothing was checked", result.errors)
        self.assertEqual(self.check("--allow-empty").code, 0)

    def test_a_run_without_a_record_is_shown(self) -> None:
        """FSD-007.14, R6.02: Missing run.md says inputs are unknown."""
        write_files(
            self.folder,
            {"flow/01-a/BRIEF.md": "# A\n", "runs/r1/01-a/out.md": "x\n"},
        )
        result = self.check()
        self.assertEqual(result.code, 0)
        self.assertIn("  Its inputs are unknown, because it has no run.md.\n", result.output)
        data = json.loads(self.check("--json").output)
        self.assertIsNone(data["runs"][0]["changes"])

    def test_unknown_and_missing_flow_are_findings(self) -> None:
        """FSD-007.13, FSD-007.14, R6.02: Bad flow exits 1."""
        write_files(
            self.folder,
            {
                "alpha/01-a/BRIEF.md": "# A\n",
                "beta/01-b/BRIEF.md": "# B\n",
                "runs/r1/01-x/verdict.md": "pass\n",
                "runs/r2/run.md": (
                    "---\nflow: sales\n---\n\n## Inputs\n\n| File | Recorded as |\n|---|---|\n"
                ),
            },
        )
        result = self.check()
        self.assertEqual(result.code, 1)
        self.assertIn(
            "runs/r1: nothing says which flow this run belongs to. Add `flow:` to its run.md.",
            result.output,
        )
        self.assertIn(
            "runs/r2/run.md: this run belongs to sales, and there is no such flow.",
            result.output,
        )

    def test_ignored_runs_need_include_ignored(self) -> None:
        """FSD-007.13, R6.02: Gitignored runs/ is skipped by default."""
        with git_repository() as folder:
            write_files(
                folder,
                {
                    ".gitignore": "runs/\n",
                    "flow/01-a/BRIEF.md": "# A\n",
                    "runs/r1/01-a/verdict.md": "pass\n",
                },
            )
            skipped = run_main(status, folder)
            self.assertEqual(skipped.code, 1)
            self.assertIn("Skipped (git ignores it): runs.", skipped.output)
            included = run_main(status, folder, "--include-ignored")
            self.assertEqual(included.code, 0)
            self.assertIn("runs/r1: finished\n", included.output)

    def test_a_workspace_inside_is_skipped(self) -> None:
        """FSD-007.15, R2.08: Inner workspace is skipped and named."""
        write_files(
            self.folder,
            {
                "flow/01-a/BRIEF.md": "# A\n",
                "runs/r1/01-a/verdict.md": "pass\n",
                "sub/AGENTS.md": "# Sub\n",
                "sub/runs/r2/01-a/verdict.md": "pass\n",
            },
        )
        result = self.check()
        self.assertEqual(result.code, 0)
        self.assertIn("runs/r1: finished", result.output)
        self.assertNotIn("runs/r2", result.output)
        self.assertIn("Skipped (a workspace of its own): sub.", result.output)

    def test_multiple_runs_sorted_with_blank_lines(self) -> None:
        """FSD-007.9, R6.02: Runs sorted with blank line each."""
        write_files(
            self.folder,
            {
                "flow/01-a/BRIEF.md": "# A\n",
                "runs/b/01-a/verdict.md": "fail: bad\x1b[2J\n",
                "runs/a/01-a/verdict.md": "pass\n",
            },
        )
        result = self.check()
        self.assertEqual(result.code, 0)
        expected = (
            "runs/a: finished\n"
            "  01-a: passed\n"
            "  Its inputs are unknown, because it has no run.md.\n"
            "\n"
            "runs/b: stopped at 01-a\n"
            "  01-a: failed: bad\\u001b[2J\n"
            "  Its inputs are unknown, because it has no run.md.\n"
            "\n"
            "0 findings. Checked 2 runs.\n"
        )
        self.assertEqual(result.output, expected)

    def test_non_utf8_name_in_recorded_folder(self) -> None:
        """FSD-007.12, R2.06: Non-UTF-8 name in folder is fine."""
        write_files(self.folder, {"flow/01-a/BRIEF.md": "# A\n", "kit/refs/a.md": "a\n"})
        refs = self.folder / "kit/refs"
        try:
            fd = os.open(os.fsencode(refs) + b"/b\xff.md", os.O_CREAT | os.O_WRONLY, 0o600)
            os.write(fd, b"bytes")
            os.close(fd)
        except OSError as error:
            self.skipTest(f"this disk refuses non-UTF-8 names: {error}")
        self.assertEqual(run_main(new_run, self.folder, "r1", "--input", "kit/refs/").code, 0)
        result = self.check()
        self.assertEqual(result.code, 0, result.output + result.errors)
        self.assertIn("0 findings. Checked 1 run.", result.output)

    def test_uses_shared_find_runs_and_choose_flow(self) -> None:
        """FSD-007.9, R6.02: status uses shared run and flow helpers."""
        write_files(
            self.folder,
            {
                "flow/01-a/BRIEF.md": "# A\n",
                "runs/r1/01-a/verdict.md": "pass\n",
                "runs/r2/inputs/in.md": "x\n",
            },
        )
        result = self.check()
        self.assertEqual(result.code, 0, result.output + result.errors)
        self.assertIn("runs/r1: finished", result.output)
        self.assertIn("Not begun yet: runs/r2.", result.output)
        self.assertEqual(status.find_runs.__module__, "_common")
        self.assertEqual(status.choose_flow.__module__, "_common")

    def test_unreadable_record_verdict_and_brief_fail(self) -> None:
        """FSD-007.13, R6.02: Unreadable files exit 1."""
        cases = (
            ("verdict", "runs/r1/01-a/verdict.md", "  01-a: unclear\n"),
            ("record", "runs/r1/run.md", "its run.md can't be read"),
            ("brief", "flow/01-a/BRIEF.md", "runs/r1: waiting at 01-a\n"),
        )
        for label, bad_path, snippet in cases:
            with self.subTest(label=label):
                workspace = self.folder / label
                write_files(
                    workspace,
                    {
                        "flow/01-a/BRIEF.md": "# A\n",
                        "runs/r1/01-a/out.md": "x\n",
                    },
                )
                if label == "record":
                    write_files(workspace, {"runs/r1/run.md": "---\nflow: flow\n---\n"})
                target = workspace / bad_path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(b"\xff\xfe")
                result = run_main(status, workspace)
                self.assertEqual(result.code, 1)
                self.assertIn(
                    f"{bad_path}: this file isn't UTF-8 text. Save it again as UTF-8.",
                    result.output,
                )
                self.assertIn(snippet, result.output)
                as_json = json.loads(run_main(status, workspace, "--json").output)
                self.assertEqual({item["rule"] for item in as_json["findings"]}, {"read"})

    def test_missing_brief_and_blank_flow_in_record(self) -> None:
        """FSD-007.13, FSD-007.14, R6.02: Missing brief/flow."""
        missing_brief = self.folder / "missing-brief"
        write_files(
            missing_brief,
            {
                "flow/01-a/BRIEF.md": "# A\n",
                "runs/r1/01-a/verdict.md": "pass\n",
                "runs/r1/02-b/out.md": "x\n",
                "runs/r1/run.md": (
                    "---\nflow: flow\n---\n\n## Inputs\n\n| File | Recorded as |\n|---|---|\n"
                ),
            },
        )
        (missing_brief / "flow/02-b").mkdir(parents=True)
        result = run_main(status, missing_brief)
        self.assertEqual(result.code, 0)
        self.assertIn("  02-b: waiting for its check\n", result.output)
        self.assertIn("0 findings. Checked 1 run.\n", result.output)

        blank_flow = self.folder / "blank-flow"
        write_files(
            blank_flow,
            {
                "alpha/01-a/BRIEF.md": "# A\n",
                "beta/01-b/BRIEF.md": "# B\n",
                "runs/r1/01-x/out.md": "x\n",
                "runs/r1/run.md": (
                    "---\nstarted: 2027-01-11\n---\n\n"
                    "## Inputs\n\n| File | Recorded as |\n|---|---|\n"
                ),
            },
        )
        result = run_main(status, blank_flow)
        self.assertEqual(result.code, 1)
        self.assertIn(
            "runs/r1: nothing says which flow this run belongs to. Add `flow:` to its run.md.",
            result.output,
        )
        self.assertIn("  01-x: waiting for its check\n", result.output)
        self.assertNotIn("and there is no such flow", result.output)


if __name__ == "__main__":
    unittest.main()
