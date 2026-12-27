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
            flag_result = self.start("run-1", flag)
            self.assertEqual(flag_result.code, 2)
            self.assertIn("unrecognized arguments", flag_result.errors)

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
            "missing": ("[Voice](../../kit/voice.md)", "reads kit/voice.md, which isn't there."),
            "outside": (
                "[Secret](../../../secret.md)",
                "reads ../../../secret.md, which isn't there.",
            ),
            "shortcut": ("[Link](../../kit/link.md)", "reads kit/link.md, which isn't there."),
            "undefined": ("[Voice][missing-ref]", "reads missing-ref, which isn't there."),
            "empty": ("[Empty]()", "has an empty link under Reads."),
            "local": ("[Local](file:///tmp/a.md)", "reads file:///tmp/a.md, which isn't there."),
        }
        for label, (link, problem) in cases.items():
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
                    f"flow/01-idea/BRIEF.md:5: this stage {problem} Fix that first.\n\n"
                    "1 finding. Checked 1 input.\n"
                )
                self.assertIn(expected, result.output)
                self.assertFalse((target / "runs").exists())
                if label == "missing":
                    as_json = run_main(new_run, target, "run-1", "--json")
                    data = json.loads(as_json.output)
                    self.assertEqual((as_json.code, data["ok"], data["added"]), (1, False, 0))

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

    def test_flow_name_needing_quotes_is_quoted(self) -> None:
        """FSD-007.1, R6.03: Flow name needing YAML quotes is quoted."""
        write_files(self.folder, {"flow #1/01-idea/BRIEF.md": "# Idea\n"})
        result = self.start("w01")
        self.assertEqual(result.code, 0, result.errors)
        text = self.read_record("w01")
        self.assertIn('flow: "flow #1"\n', text)
        self.assertEqual(common.read_record(text, "runs/w01/run.md").problems, [])

    def test_top_level_flow_chosen_with_dot(self) -> None:
        """FSD-007.8, R6.03: --flow . selects a top-level flow."""
        write_files(self.folder, {"01-idea/BRIEF.md": "# Idea\n", "other/01-a/BRIEF.md": "# A\n"})
        result = self.start("w01", "--flow", ".")
        self.assertEqual(result.code, 0, result.errors)
        self.assertIn("Next: 01-idea/BRIEF.md", result.output)
        self.assertIn("flow: .\n", self.read_record("w01"))

    def test_existing_run_preserves_endings_and_skips_dupes(self) -> None:
        """FSD-007.6, R6.03: Add keeps endings and skips duplicates."""
        write_files(self.folder, BASIC_FLOW | {"media/a.txt": "a\n"})
        self.assertEqual(self.start("w01").code, 0)
        run_md = self.folder / "runs/w01/run.md"
        base = run_md.read_text(encoding="utf-8")
        crlf = base.replace("\n", "\r\n")
        cr = base.replace("\n", "\r")
        digest = common.record_input(common.Workspace(str(self.folder)), "media/a.txt")
        row = f"| [media/a.txt](../../media/a.txt) | {digest} |"
        cases = {
            "lf_mixed": (f"{base}\r\nNote.\r\n", f"{base}{row}\n\r\nNote.\r\n"),
            "cr_only": (cr, f"{cr}{row}\r"),
            "no_lf": (base.rstrip("\n"), base.rstrip("\n") + f"\n{row}\n"),
            "no_crlf": (crlf.rstrip("\r\n"), crlf.rstrip("\r\n") + f"\r\n{row}\r\n"),
        }
        for label, (before, after) in cases.items():
            with self.subTest(label):
                run_md.write_bytes(before.encode("utf-8"))
                added = self.start("w01", "--input", "media/a.txt", "--input", "media/a.txt")
                self.assertEqual(added, Result(0, "runs/w01/run.md: 1 input added.\n", ""))
                self.assertEqual(run_md.read_bytes().decode("utf-8"), after)
        again = self.start("w01", "--input", "media/a.txt", "--json")
        self.assertEqual((again.code, json.loads(again.output)["added"]), (0, 0))

    def test_broken_or_unwritable_existing_record_fails(self) -> None:
        """FSD-007.6, R6.03: Bad or unwritable run.md fails with 1."""
        write_files(self.folder, BASIC_FLOW | {"media/a.txt": "a\n"})
        self.assertEqual(self.start("w01").code, 0)
        run_md = self.folder / "runs/w01/run.md"
        for content, rule, line, needle in (
            (b"---\nflow: flow\n---\n\n# w01\n", "run", 1, "Inputs"),
            (b"\xff\xfe", "read", None, "UTF-8"),
        ):
            run_md.write_bytes(content)
            res = self.start("w01", "--input", "media/a.txt", "--json")
            data = json.loads(res.output)
            self.assertEqual((res.code, data["ok"], data["added"]), (1, False, 0))
            finding = data["findings"][0]
            self.assertEqual((finding["rule"], finding["line"]), (rule, line))
            self.assertIn(needle, finding["message"])
        run_md.write_text(
            "---\nflow: flow\n---\n\n## Inputs\n\n| File | Recorded as |\n|---|---|\n",
            encoding="utf-8",
            newline="\n",
        )
        with mock.patch.object(new_run, "write_text", side_effect=OSError(28, "disk full")):
            unwritable = self.start("w01", "--input", "media/a.txt", "--json")
        self.assertEqual((unwritable.code, json.loads(unwritable.output)["added"]), (1, 0))
        if hasattr(os, "getuid") and os.getuid() != 0:
            run_md.chmod(0)
            self.addCleanup(run_md.chmod, 0o600)
            closed = self.start("w01", "--input", "media/a.txt", "--json")
            self.assertEqual((closed.code, json.loads(closed.output)["added"]), (1, 0))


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
        other_dir = tempfile.TemporaryDirectory()
        self.addCleanup(other_dir.cleanup)
        outside_file = Path(other_dir.name) / "secret.txt"
        outside_file.write_text("no", encoding="utf-8")
        make_shortcut(self.folder / "out_link.txt", outside_file)
        for bad, phrase in (
            ("link.txt", "this is a shortcut, so it wasn't recorded."),
            ("out_link.txt", "this is outside the workspace. Copy it in first"),
            ("", "there is no such file or folder"),
            ("../outside.txt", "this is outside the workspace. Copy it in first"),
        ):
            res = self.start("w01", "--input", bad)
            self.assertEqual(res.code, 2)
            self.assertIn(f"--input {bad}: {phrase}", res.errors)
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
        write_files(self.folder, {"runs/w01/notes.md": "own\n"})
        own_note = self.start("w01", "--input", "runs/w01/notes.md")
        self.assertEqual(own_note.code, 0, own_note.errors)
        self.assertIn("runs/w01/notes.md", self.read_record("w01"))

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
        self.assertEqual(data["added"], 0)
        self.assertEqual(data["findings"][0]["rule"], "read")
        self.assertEqual(
            data["findings"][0]["message"],
            "this name can't be written as text. Rename the file.",
        )
        if hasattr(os, "getuid") and os.getuid() != 0:
            raw_path = Path(os.fsdecode(os.fsencode(inputs_dir) + b"/b\xff.md"))
            raw_path.chmod(0)
            self.addCleanup(raw_path.chmod, 0o600)
            closed = run_program(f"{SCRIPTS}/new_run.py", self.folder, "r1", "--json")
            self.assertEqual(closed.code, 1)
            self.assertEqual(len(json.loads(closed.output)["findings"]), 1)

    def test_unreadable_file_in_folder_is_named(self) -> None:
        """FSD-007.4, R6.03: Unreadable file in folder is named."""
        if not hasattr(os, "getuid") or os.getuid() == 0:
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
        as_file = self.start("w01")
        self.assertEqual(as_file.code, 2)
        self.assertIn("runs: this is a file, not a folder", as_file.errors)
        (self.folder / "runs").unlink()
        write_files(self.folder, {"real_dir/a.txt": "a"})
        make_shortcut(self.folder / "runs", self.folder / "real_dir")
        as_link = self.start("w01")
        self.assertEqual(as_link.code, 2)
        self.assertIn("runs: this is a shortcut, not a folder", as_link.errors)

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
        self.assertEqual(data["format"], 1)
        self.assertIs(data["ok"], True)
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
            as_json = self.start("w01", "--json")
        self.assertEqual(result.code, 1)
        self.assertIn("this file can't be written: No space left on device.", result.output)
        self.assertFalse((self.folder / "runs/w01/run.md").exists())
        data = json.loads(as_json.output)
        self.assertEqual((as_json.code, data["ok"], data["added"]), (1, False, 0))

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

    def test_absolute_dot_inputs_and_folder_input(self) -> None:
        """FSD-007.2, FSD-007.4, R6.03: Dot paths and folder --input."""
        write_files(self.folder, BASIC_FLOW | {"media/clips/a.txt": "clip\n"})
        anchor = Path(self.folder.anchor)
        tail = Path(*self.folder.parts[1:]) / "kit/voice.md"
        result = self.start(
            "w01",
            "--input",
            str(self.folder / "kit" / ".." / "kit" / "voice.md"),
            "--input",
            str(anchor / ".." / tail),
            "--input",
            str(anchor / self.folder.parts[1] / ".." / tail),
            "--input",
            "media/clips",
        )
        self.assertEqual(result.code, 0, result.errors)
        record = common.read_record(self.read_record("w01"), "runs/w01/run.md")
        paths = [item.path for item in record.inputs]
        self.assertIn("kit/voice.md", paths)
        self.assertIn("media/clips/", paths)
        self.assertNotIn("kit/../kit/voice.md", paths)

    def test_empty_file_and_shortcut_run_entries(self) -> None:
        """FSD-007.5, R6.03: Empty, file and shortcut run entries."""
        write_files(self.folder, BASIC_FLOW | {"runs/w02": "x", "real_dir/a.txt": "a"})
        (self.folder / "runs/w01").mkdir(parents=True)
        make_shortcut(self.folder / "runs/w03", self.folder / "real_dir")
        empty = self.start("w01")
        self.assertEqual(empty.code, 0, empty.errors)
        as_file = self.start("w02")
        self.assertEqual(as_file.code, 2)
        self.assertIn("w02: this is a file, not a folder", as_file.errors)
        as_link = self.start("w03")
        self.assertEqual(as_link.code, 2)
        self.assertIn("w03: this is a shortcut, not a folder", as_link.errors)

    def test_fifo_input_stops_with_exit_2(self) -> None:
        """FSD-007.2, R6.03: Non-ordinary --input fails with exit 2."""
        if not hasattr(os, "mkfifo"):
            self.skipTest("this system can't make named pipes")
        write_files(self.folder, BASIC_FLOW)
        os.mkfifo(self.folder / "pipe")
        result = self.start("w01", "--input", "pipe")
        self.assertEqual(result.code, 2)
        self.assertIn("--input pipe: this isn't an ordinary file or folder", result.errors)

    def test_unreadable_paths_fail_cleanly(self) -> None:
        """FSD-007.2, FSD-007.4, R6.03: Closed paths fail cleanly."""
        if not hasattr(os, "getuid") or os.getuid() == 0:
            self.skipTest("this needs a system and user with closed files")
        for label, rel in (("closed_runs", "runs"), ("closed_run", "runs/w01")):
            phrase = f"{rel}: this folder can't be opened"
            with self.subTest(label):
                target = self.folder / label
                write_files(target, BASIC_FLOW)
                closed = target / rel
                closed.mkdir(parents=True)
                closed.chmod(0)
                self.addCleanup(closed.chmod, 0o700)
                result = run_main(new_run, target, "w01")
                self.assertEqual(result.code, 2)
                self.assertIn(phrase, result.errors)
        with git_repository() as ignored_ws:
            write_files(ignored_ws, BASIC_FLOW | {".gitignore": "runs/\n"})
            closed = ignored_ws / "runs/w01/inputs"
            closed.mkdir(parents=True)
            closed.chmod(0)
            try:
                res = run_main(new_run, ignored_ws, "w01")
            finally:
                closed.chmod(0o700)
            self.assertEqual(res.code, 1)
            self.assertIn("runs/w01/inputs: this folder can't be opened", res.output)
        existing = self.folder / "existing_closed"
        write_files(existing, BASIC_FLOW | {"media/secret.txt": "x"})
        self.assertEqual(run_main(new_run, existing, "w01").code, 0)
        secret = existing / "media/secret.txt"
        secret.chmod(0)
        self.addCleanup(secret.chmod, 0o600)
        added = run_main(new_run, existing, "w01", "--input", "media/secret.txt", "--json")
        data = json.loads(added.output)
        self.assertEqual((added.code, data["ok"], data["added"]), (1, False, 0))

    def test_brief_problems_sort_order_and_git_notice(self) -> None:
        """FSD-007.2, R6.03: Bad briefs, order and git notice."""
        bad_bytes = self.folder / "bad_bytes"
        write_files(bad_bytes, {"flow/01-a/BRIEF.md": "# A\n"})
        (bad_bytes / "flow/01-a/BRIEF.md").write_bytes(b"\xff\xfe")
        unreadable = run_main(new_run, bad_bytes, "w01")
        self.assertEqual(unreadable.code, 1)
        self.assertIn("UTF-8", unreadable.output)
        fence = self.folder / "fence"
        write_files(fence, {"flow/01-a/BRIEF.md": "# A\n\n```\nopen\n"})
        unclosed = run_main(new_run, fence, "w01")
        self.assertEqual(unclosed.code, 1)
        self.assertIn("flow/01-a/BRIEF.md", unclosed.output)
        ordered = self.folder / "ordered"
        reads = "# A\n\n## Reads\n\n- [Z](../../kit/z.md)\n- [A](../../kit/a.md)\n"
        write_files(ordered, {"flow/01-a/BRIEF.md": reads})
        sorted_out = run_main(new_run, ordered, "w01")
        self.assertEqual(sorted_out.code, 1)
        self.assertLess(sorted_out.output.index("kit/z.md"), sorted_out.output.index("kit/a.md"))
        no_git = self.folder / "no_git"
        write_files(no_git, BASIC_FLOW)
        with mock.patch.dict(os.environ, {"PATH": ""}):
            noticed = run_main(new_run, no_git, "w01")
        self.assertEqual(noticed.code, 0, noticed.errors)
        note = "Note: git isn't installed, so files that it ignores weren't skipped."
        self.assertIn(note, noticed.output)


if __name__ == "__main__":
    unittest.main()
