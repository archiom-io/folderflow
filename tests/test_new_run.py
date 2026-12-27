"""Tests for starting runs and recording inputs (FSD-007)."""

import hashlib
import json
import os
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

from helpers import (
    Result,
    git_repository,
    list_names,
    load_script,
    make_shortcut,
    run_main,
    run_program,
    write_files,
)

SCRIPTS = "skills/folderflow/scripts"
new_run = load_script(f"{SCRIPTS}/new_run.py")
check_links = load_script(f"{SCRIPTS}/check_links.py")
common = load_script(f"{SCRIPTS}/_common.py")

BASIC_FLOW = {
    "flow/01-idea/BRIEF.md": (
        "# Idea\n\n## Reads\n\n- [Voice](../../kit/voice.md)\n"
        "- [Docs](https://example.com/help)\n"
        "- [Self](#idea)\n"
        "- [Same](BRIEF.md)\n\n"
        "## Does\n\n- Write an idea.\n\n"
        "## Writes\n\n- `01-idea/idea.md`\n\n"
        "## Gate\n\n- Checker: person\n- Fits the channel.\n"
    ),
    "flow/02-script/BRIEF.md": (
        "# Script\n\n## Reads\n\n- `01-idea/idea.md`\n"
        "- [Voice](../../kit/voice.md)\n"
        "- [Refs](../../kit/refs/)\n\n"
        "## Does\n\n- Draft it.\n\n"
        "## Writes\n\n- `02-script/script.md`\n\n"
        "## Gate\n\n- Checker: model\n- Short enough.\n"
    ),
    "kit/voice.md": "Speak plainly.\n",
    "kit/refs/a.txt": "alpha\n",
    "kit/refs/sub/b.txt": "beta\n",
}


class NewRunTest(unittest.TestCase):
    """A test with an empty workspace of its own."""

    def setUp(self) -> None:
        """Create a temporary workspace folder."""
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name).resolve()

    def start(self, *arguments: str) -> Result:
        """Run new_run.py on this workspace."""
        return run_main(new_run, self.folder, *arguments)

    def read_record(self, name: str) -> str:
        """Return the text of a run's record."""
        return (self.folder / "runs" / name / "run.md").read_text(encoding="utf-8")


class CreatingRuns(NewRunTest):
    """Making a run folder and writing its record."""

    def test_a_run_gets_its_folder_and_record(self) -> None:
        """FSD-007.1, R6.03: Run gets inputs/ and run.md."""
        write_files(self.folder, BASIC_FLOW)
        result = self.start("2027-01-studio-tour")
        expected = "Wrote runs/2027-01-studio-tour/run.md: 4 inputs. Next: flow/01-idea/BRIEF.md\n"
        self.assertEqual(result, Result(0, expected, ""))
        self.assertEqual(
            list_names(self.folder / "runs/2027-01-studio-tour"), ["inputs", "run.md"]
        )
        text = self.read_record("2027-01-studio-tour")
        self.assertIn(f"flow: flow\nstarted: {date.today().isoformat()}\n", text)
        self.assertIn("# 2027-01-studio-tour\n", text)
        self.assertEqual(run_main(check_links, self.folder).code, 0)

    def test_a_run_fails_without_a_flow_or_flags(self) -> None:
        """FSD-007.1, R6.03: Missing flow stops with exit code 2."""
        write_files(self.folder, {"flow/01-idea/notes.md": "no brief\n"})
        result = self.start("run-1")
        self.assertEqual((result.code, result.output), (2, ""))
        self.assertIn(f"{self.folder}: there is no flow in this workspace", result.errors)
        for flag in ("--allow-empty", "--include-templates"):
            self.assertEqual(self.start("run-1", flag).code, 2)

    def test_everything_that_goes_in_is_recorded(self) -> None:
        """FSD-007.2, R6.03: Briefs, Reads, inputs and flags."""
        write_files(
            self.folder,
            BASIC_FLOW
            | {
                "runs/w01/inputs/b.txt": "b\n",
                "runs/w01/inputs/a.txt": "a\n",
                "media/clip.mp4": "clip",
                "kit/templates/tpl.md": "tpl",
            },
        )
        result = self.start(
            "w01",
            "--input",
            "media/clip.mp4",
            "--input",
            "kit/templates/tpl.md",
            "--input",
            str(self.folder / "kit/voice.md"),
        )
        self.assertEqual(result.code, 0, result.errors)
        record = common.read_record(self.read_record("w01"), "runs/w01/run.md")
        self.assertEqual(record.problems, [])
        self.assertEqual(
            [item.path for item in record.inputs],
            [
                "flow/01-idea/BRIEF.md",
                "flow/02-script/BRIEF.md",
                "kit/voice.md",
                "kit/refs/",
                "runs/w01/inputs/a.txt",
                "runs/w01/inputs/b.txt",
                "media/clip.mp4",
                "kit/templates/tpl.md",
            ],
        )

    def test_broken_reads_link_stops_and_writes_nothing(self) -> None:
        """FSD-007.2, R6.03: Bad Reads links fail without writing."""
        cases = {
            "missing": ("[Voice](../../kit/voice.md)", "kit/voice.md"),
            "outside": ("[Secret](../../../secret.md)", "../../../secret.md"),
            "shortcut": ("[Link](../../kit/link.md)", "kit/link.md"),
        }
        for label, (link, shown) in cases.items():
            with self.subTest(label):
                target = self.folder / label
                write_files(
                    target,
                    {
                        "flow/01-idea/BRIEF.md": f"# Idea\n\n## Reads\n\n- {link}\n",
                        "real.md": "hi",
                    },
                )
                if label == "shortcut":
                    (target / "kit").mkdir(parents=True)
                    make_shortcut(target / "kit/link.md", target / "real.md")
                result = run_main(new_run, target, "run-1")
                self.assertEqual(result.code, 1)
                expected = (
                    f"flow/01-idea/BRIEF.md:5: this stage reads {shown},"
                    " which isn't there. Fix that first."
                )
                self.assertIn(expected, result.output)
                self.assertFalse((target / "runs").exists())

    def test_a_hash_for_small_files_and_a_reason_for_large_ones(self) -> None:
        """FSD-007.3, R6.03, R10.10: Exact 16 MB boundary."""
        write_files(self.folder, BASIC_FLOW)
        exact = self.folder / "media/exact.bin"
        large = self.folder / "media/large.bin"
        exact.parent.mkdir(parents=True)
        with exact.open("wb") as file:
            file.truncate(common.BIGGEST_INPUT)
        with large.open("wb") as file:
            file.truncate(common.BIGGEST_INPUT + 1)
        os.utime(large, (1_800_000_000, 1_800_000_000))
        result = self.start("w01", "--input", "media/exact.bin", "--input", "media/large.bin")
        self.assertEqual(result.code, 0, result.errors)
        record = common.read_record(self.read_record("w01"), "runs/w01/run.md")
        by_path = {item.path: item.recorded for item in record.inputs}
        self.assertTrue(by_path["media/exact.bin"].startswith("sha256:"))
        self.assertEqual(
            by_path["media/large.bin"],
            "size:16777217 modified:2027-01-15T08:00:00Z (over 16 MB)",
        )

    def test_a_folder_is_one_line(self) -> None:
        """FSD-007.4, R6.03: Folder hash skips .git and shortcuts."""
        write_files(
            self.folder,
            BASIC_FLOW
            | {
                "kit/refs/.git/config": "ignored",
                "outside.txt": "outside",
            },
        )
        make_shortcut(self.folder / "kit/refs/link.txt", self.folder / "outside.txt")
        self.assertEqual(self.start("w01").code, 0)
        record = common.read_record(self.read_record("w01"), "runs/w01/run.md")
        by_path = {item.path: item.recorded for item in record.inputs}
        hash_a = hashlib.sha256(b"alpha\n").hexdigest()
        hash_b = hashlib.sha256(b"beta\n").hexdigest()
        expected = hashlib.sha256(f"a.txt\t{hash_a}\nsub/b.txt\t{hash_b}\n".encode()).hexdigest()
        self.assertEqual(by_path["kit/refs/"], f"files:2 sha256:{expected}")

    def test_ignored_inputs_are_recorded_and_templates_not_skipped(self) -> None:
        """FSD-007.2, FSD-007.3, R6.03: Disk is checked, not flags."""
        with git_repository() as folder:
            write_files(
                folder,
                BASIC_FLOW
                | {
                    ".gitignore": "media/\n",
                    "media/raw.txt": "secret\n",
                    "kit/templates/note.md": "tpl\n",
                },
            )
            result = run_main(new_run, folder, "w01", "--input", "media/raw.txt")
            self.assertEqual(result.code, 0, result.errors)
            self.assertNotIn("template folder", result.output)
            self.assertIn("Skipped (git ignores it): media.", result.output)
            text = (folder / "runs/w01/run.md").read_text(encoding="utf-8")
            self.assertIn("media/raw.txt", text)

    def test_a_run_that_exists_is_left_alone(self) -> None:
        """FSD-007.5, R6.03: Existing or case-matching run stops."""
        write_files(self.folder, BASIC_FLOW)
        self.assertEqual(self.start("2027-01-studio-tour").code, 0)
        before = self.read_record("2027-01-studio-tour")
        result = self.start("2027-01-studio-tour")
        self.assertEqual(result.code, 2)
        self.assertIn("this run exists already", result.errors)
        upper = self.start("2027-01-Studio-Tour")
        self.assertEqual(upper.code, 2)
        self.assertIn(
            "2027-01-Studio-Tour: there is already a run called 2027-01-studio-tour",
            upper.errors,
        )
        self.assertEqual(self.read_record("2027-01-studio-tour"), before)

    def test_a_folder_with_only_inputs_is_filled_in(self) -> None:
        """FSD-007.5, R6.03: Only inputs/ is not a begun run yet."""
        write_files(self.folder, BASIC_FLOW | {"runs/w01/inputs/notes.md": "notes\n"})
        result = self.start("w01")
        self.assertEqual(result.code, 0, result.errors)
        text = self.read_record("w01")
        self.assertIn("runs/w01/inputs/notes.md", text)

    def test_inputs_can_be_added_later(self) -> None:
        """FSD-007.6, R6.03: Appends below table, keeps bytes."""
        write_files(self.folder, BASIC_FLOW | {"media/a.txt": "a\n", "media/b.txt": "b\n"})
        self.assertEqual(self.start("w01").code, 0)
        run_md = self.folder / "runs/w01/run.md"
        original = (
            run_md.read_text(encoding="utf-8").replace("\n", "\r\n") + "\r\nMy own note.\r\n"
        )
        run_md.write_bytes(original.encode())
        added = self.start("w01", "--input", "media/a.txt")
        self.assertEqual(added, Result(0, "runs/w01/run.md: 1 input added.\n", ""))
        updated = run_md.read_bytes().decode("utf-8")
        self.assertTrue(updated.endswith("\r\n\r\nMy own note.\r\n"))
        self.assertIn("media/a.txt", updated)
        again = self.start("w01", "--input", "media/a.txt")
        self.assertEqual(
            again,
            Result(0, "runs/w01/run.md: nothing added, because it's all there already.\n", ""),
        )
        with_flow = self.start("w01", "--flow", "flow", "--input", "media/b.txt")
        self.assertEqual(with_flow.code, 2)
        self.assertIn("--flow: a run that has begun keeps its flow", with_flow.errors)

    def test_add_to_run_without_record_stops(self) -> None:
        """FSD-007.6, R6.03: Adding without run.md exits with 2."""
        write_files(
            self.folder,
            BASIC_FLOW | {"runs/w01/01-idea/idea.md": "hi\n", "media/a.txt": "a\n"},
        )
        result = self.start("w01", "--input", "media/a.txt")
        self.assertEqual(result.code, 2)
        self.assertIn("w01: this run has no run.md to add to", result.errors)

    def test_names_have_to_work_on_windows(self) -> None:
        """FSD-007.7, R2.06: Invalid Windows names exit with 2."""
        write_files(self.folder, BASIC_FLOW)
        bad = [
            "tour: part 1",
            "a<b",
            "a>b",
            'a"b',
            "a/b",
            "a\\b",
            "a|b",
            "a?b",
            "a*b",
            "bad\x07name",
            "ends.",
            "ends ",
            "",
            ".",
            "..",
            "CON",
            "con.txt",
            "PRN",
            "aux.md",
            "NUL",
            "COM1",
            "com9.log",
            "LPT1",
            "lpt9.md",
        ]
        for name in bad:
            with self.subTest(name=name):
                result = self.start(name)
                self.assertEqual(result.code, 2)
        colon = self.start("tour: part 1")
        self.assertIn(
            "tour: part 1: this name contains a colon. Pick one like 2027-01-studio-tour",
            colon.errors,
        )
        self.assertEqual(self.start("2027-01-会议 (1)").code, 0)

    def test_several_flows_need_a_choice(self) -> None:
        """FSD-007.8, R6.03: Multiple flows require --flow."""
        write_files(
            self.folder,
            {
                "invoices/01-list/BRIEF.md": "# List\n",
                "outreach/01-find/BRIEF.md": "# Find\n",
            },
        )
        missing = self.start("w01")
        self.assertEqual(missing.code, 2)
        self.assertIn(
            "there is more than one flow. Add --flow with one of: invoices, outreach",
            missing.errors,
        )
        unknown = self.start("w01", "--flow", "sales")
        self.assertEqual(unknown.code, 2)
        self.assertIn(
            "--flow sales: there is no such flow. There is: invoices, outreach",
            unknown.errors,
        )
        good = self.start("w01", "--flow", "outreach/")
        self.assertEqual(good.code, 0, good.errors)
        self.assertIn("Next: outreach/01-find/BRIEF.md", good.output)


class InputsAndEdgeCases(NewRunTest):
    """Input flags, links, JSON and error handling."""

    def test_bad_input_flag_stops_with_exit_2(self) -> None:
        """FSD-007.2, R6.03: Bad --input paths exit with 2."""
        write_files(self.folder, BASIC_FLOW | {"real.txt": "x"})
        make_shortcut(self.folder / "link.txt", self.folder / "real.txt")
        missing = self.start("w01", "--input", "clip.mp4")
        self.assertEqual(missing.code, 2)
        self.assertIn("--input clip.mp4: there is no such file or folder", missing.errors)
        outside = self.start("w01", "--input", "/home/kai/tour.mp4")
        self.assertEqual(outside.code, 2)
        self.assertIn(
            "--input /home/kai/tour.mp4: this is outside the workspace. Copy it in first",
            outside.errors,
        )
        shortcut = self.start("w01", "--input", "link.txt")
        self.assertEqual(shortcut.code, 2)
        self.assertFalse((self.folder / "runs").exists())

    def test_input_rejects_workspace_runs_and_self(self) -> None:
        """FSD-007.2, R6.03: Whole workspace, runs or self stop."""
        write_files(self.folder, BASIC_FLOW | {"runs/other/note.md": "ok\n"})
        for bad in (".", str(self.folder)):
            with self.subTest(bad=bad):
                result = self.start("w01", "--input", bad)
                self.assertEqual(result.code, 2)
                self.assertIn(
                    f"--input {bad}: this is the whole workspace. Name what the run needs",
                    result.errors,
                )
        for bad in ("runs", "runs/w01", "runs/w01/run.md"):
            with self.subTest(bad=bad):
                result = self.start("w01", "--input", bad)
                self.assertEqual(result.code, 2)
                self.assertIn(
                    f"--input {bad}: a run can't record the runs folder or itself",
                    result.errors,
                )
        other = self.start("w01", "--input", "runs/other/note.md")
        self.assertEqual(other.code, 0, other.errors)
        self.assertIn("runs/other/note.md", self.read_record("w01"))

    def test_non_utf8_name_in_folder_and_alone(self) -> None:
        """FSD-007.4, R2.06: Non-UTF-8 names work in folders only."""
        write_files(self.folder, BASIC_FLOW)
        refs = self.folder / "kit/refs"
        try:
            fd = os.open(os.fsencode(refs) + b"/b\xff.md", os.O_CREAT | os.O_WRONLY, 0o600)
            os.write(fd, b"bytes")
            os.close(fd)
        except OSError as error:
            self.skipTest(f"this disk refuses non-UTF-8 names: {error}")
        ok = self.start("ok-run")
        self.assertEqual(ok.code, 0, ok.output + ok.errors)
        inputs_dir = self.folder / "runs/r1/inputs"
        inputs_dir.mkdir(parents=True)
        fd = os.open(os.fsencode(inputs_dir) + b"/b\xff.md", os.O_CREAT | os.O_WRONLY, 0o600)
        os.write(fd, b"bytes")
        os.close(fd)
        alone = self.start("r1")
        self.assertEqual(alone.code, 1)
        self.assertIn(
            "this name can't be written as text. Rename the file.",
            alone.output,
        )
        self.assertFalse((self.folder / "runs/r1/run.md").exists())
        as_json = run_program(f"{SCRIPTS}/new_run.py", self.folder, "r1", "--json")
        self.assertEqual(as_json.code, 1)
        data = json.loads(as_json.output)
        self.assertEqual(data["findings"][0]["rule"], "read")
        self.assertEqual(
            data["findings"][0]["message"],
            "this name can't be written as text. Rename the file.",
        )

    def test_unreadable_file_in_folder_is_named(self) -> None:
        """FSD-007.4, R6.03: Unreadable file in folder is named."""
        if not hasattr(os, "chmod") or os.getuid() == 0:
            self.skipTest("this needs a system and user with closed files")
        write_files(self.folder, BASIC_FLOW | {"kit/refs/secret.md": "no\n"})
        secret = self.folder / "kit/refs/secret.md"
        secret.chmod(0)
        self.addCleanup(secret.chmod, 0o600)
        result = self.start("w01")
        self.assertEqual(result.code, 1)
        self.assertIn(
            "kit/refs/secret.md: this file can't be opened: Permission denied.",
            result.output,
        )
        self.assertFalse((self.folder / "runs/w01/run.md").exists())

    def test_runs_as_file_or_shortcut_stops(self) -> None:
        """FSD-007.5, R6.03: runs/ file or shortcut stops with 2."""
        write_files(self.folder, BASIC_FLOW | {"runs": "not a dir"})
        self.assertEqual(self.start("w01").code, 2)
        (self.folder / "runs").unlink()
        write_files(self.folder, {"real_dir/a.txt": "a"})
        make_shortcut(self.folder / "runs", self.folder / "real_dir")
        self.assertEqual(self.start("w01").code, 2)

    def test_odd_names_make_valid_links(self) -> None:
        """FSD-007.2, R2.06: Odd names pass the link check."""
        write_files(
            self.folder,
            {
                "flow/01-a/BRIEF.md": "# A\n",
                "media/clip (1) [final].txt": "x",
                "media/会議 メモ.txt": "y",
            },
        )
        result = self.start(
            "run [1]",
            "--input",
            "media/clip (1) [final].txt",
            "--input",
            "media/会議 メモ.txt",
        )
        self.assertEqual(result.code, 0, result.errors)
        links = run_main(check_links, self.folder)
        self.assertEqual(links.code, 0, links.output)

    def test_json_output_has_extra_fields(self) -> None:
        """FSD-007.1, R6.03: JSON includes run, next and added."""
        write_files(self.folder, BASIC_FLOW)
        result = self.start("w01", "--json")
        self.assertEqual(result.code, 0)
        data = json.loads(result.output)
        self.assertEqual(data["checked"], {"inputs": 4})
        self.assertEqual(data["run"], "runs/w01")
        self.assertEqual(data["next"], "flow/01-idea/BRIEF.md")
        self.assertEqual(data["added"], 4)

    def test_write_error_leaves_no_half_made_record(self) -> None:
        """FSD-007.1, R6.03: Failed write prints no traceback."""
        write_files(self.folder, BASIC_FLOW)
        full = OSError(28, "No space left on device")
        with mock.patch.object(new_run, "write_text", side_effect=full):
            result = self.start("w01")
        self.assertEqual(result.code, 1)
        self.assertIn("this file can't be written: No space left on device.", result.output)
        self.assertFalse((self.folder / "runs/w01/run.md").exists())

    def test_inner_workspace_is_skipped(self) -> None:
        """FSD-007.15, R2.08: Inner workspace is skipped and named."""
        write_files(
            self.folder,
            BASIC_FLOW | {"sub/AGENTS.md": "# Sub\n", "sub/flow/01-x/BRIEF.md": "# X\n"},
        )
        result = run_program(f"{SCRIPTS}/new_run.py", self.folder, "w01")
        self.assertEqual(result.code, 0, result.errors)
        self.assertIn("Skipped (a workspace of its own): sub.", result.output)

    def test_shared_record_and_compare_helpers(self) -> None:
        """FSD-007.3, R10.10: Hand hash and no-Python compare."""
        write_files(self.folder, {"a.txt": "hello\n", "dir/x.txt": "x\n"})
        workspace = common.Workspace(str(self.folder))
        recorded = common.record_input(workspace, "a.txt")
        self.assertEqual(common.compare_input(workspace, "a.txt", recorded), "same")
        large = self.folder / "big.bin"
        with large.open("wb") as file:
            file.truncate(common.BIGGEST_INPUT + 1)
        os.utime(large, (1_800_000_000, 1_800_000_000))
        big_hash = hashlib.sha256(b"\0" * (common.BIGGEST_INPUT + 1)).hexdigest()
        self.assertEqual(common.compare_input(workspace, "big.bin", f"sha256:{big_hash}"), "same")
        meta = "size:16777217 modified:2027-01-15T08:00:00Z (no Python)"
        self.assertEqual(common.compare_input(workspace, "big.bin", meta), "same")
        os.utime(large, (1_800_000_002, 1_800_000_002))
        self.assertEqual(common.compare_input(workspace, "big.bin", meta), "same")
        os.utime(large, (1_800_000_003, 1_800_000_003))
        self.assertEqual(common.compare_input(workspace, "big.bin", meta), "date")
        self.assertEqual(common.compare_input(workspace, "dir/", "files:1 (no Python)"), "same")
        self.assertEqual(common.compare_input(workspace, "dir/", "files:2 (no Python)"), "changed")
        self.assertEqual(common.compare_input(workspace, "a.txt", "not recorded"), "unknown")
        broken = common.read_record(
            "---\r\nflow: flow\r\n---\r\n\r\n## Inputs\r\n\r\n| a | b |\r\n"
        )
        self.assertEqual(broken.problems[0].rule, "run")


if __name__ == "__main__":
    unittest.main()
