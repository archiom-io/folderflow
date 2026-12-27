"""Tests for what all tools have in common (FSD-002).

What says "for every tool" runs each tool that exists.
"""

import ast
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from helpers import (
    ROOT,
    Result,
    git_repository,
    list_names,
    load_script,
    make_shortcut,
    run_git,
    run_main,
    run_program,
    write_files,
)

SCRIPTS = "skills/folderflow/scripts"
common = load_script(f"{SCRIPTS}/_common.py")
TOOLS = {
    path.stem: load_script(f"{SCRIPTS}/{path.name}")
    for path in sorted((ROOT / SCRIPTS).glob("[!_]*.py"))
}
check_links = TOOLS["check_links"]

GOOD = {"home.md": "# Home\n\n[Offer](offer.md)\n", "offer.md": "# Offer\n"}
BROKEN = "[Prices](prices.md)\n"


class ToolTest(unittest.TestCase):
    """A test with an empty folder to work in."""

    def setUp(self) -> None:
        """Make the folder."""
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name).resolve()

    def check(self, *arguments: str, folder: Path | None = None) -> Result:
        """Run the link checker on the folder."""
        return run_main(check_links, folder or self.folder, *arguments)

    def check_json(self, *arguments: str, folder: Path | None = None) -> dict:
        """Run it with --json, and return what it printed."""
        return json.loads(self.check("--json", *arguments, folder=folder).output)


class Arguments(ToolTest):
    """Starting a tool, and its exit codes."""

    def test_missing_folder_stops(self) -> None:
        """FSD-002.1, R2.01: It has to be there."""
        for name, tool in TOOLS.items():
            with self.subTest(name):
                self.assertEqual(run_main(tool).code, 2)
                extra = ("run-1",) if name == "new_run" else ()
                result = run_main(tool, self.folder / "my-clients", *extra)
                self.assertEqual((result.code, result.output), (2, ""))
                self.assertIn(f"{name}.py: error: ", result.errors)
                self.assertIn("my-clients: there is no folder with this name", result.errors)
                self.assertIn("usage:", result.errors)

    def test_file_instead_of_folder_stops(self) -> None:
        """FSD-002.1, R2.01: A file is wrong use, too."""
        write_files(self.folder, {"notes.md": "# Notes\n"})
        for name, tool in TOOLS.items():
            with self.subTest(name):
                extra = ("run-1",) if name == "new_run" else ()
                result = run_main(tool, self.folder / "notes.md", *extra)
                self.assertEqual((result.code, result.output), (2, ""))
                self.assertIn("notes.md: this is a file, not a folder", result.errors)

    def test_wrong_arguments_stop(self) -> None:
        """FSD-002.2, R2.01: Flags are known and written in full."""
        write_files(self.folder, GOOD)
        for name, tool in TOOLS.items():
            extra = ("run-1",) if name == "new_run" else ()
            for wrong in (["--quick"], ["--allow"], ["another-folder"]):
                with self.subTest(name, wrong=wrong):
                    result = run_main(tool, self.folder, *extra, *wrong)
                    self.assertEqual((result.code, result.output), (2, ""))
                    self.assertIn(f"unrecognized arguments: {wrong[0]}", result.errors)
        self.assertEqual(self.check("--graph").code, 2)

    def test_nothing_to_check_is_a_failure(self) -> None:
        """FSD-002.3, R2.02: An empty check isn't a good one."""
        for name, tool in TOOLS.items():
            if name == "new_run":
                continue
            with self.subTest(name):
                result = run_main(tool, self.folder)
                self.assertEqual(result.code, 1)
                self.assertIn("Checked 0 ", result.output)
                self.assertIn("so nothing was checked", result.errors)
        result = json.loads(run_main(check_links, self.folder, "--json").output)
        self.assertFalse(result["ok"])

    def test_empty_can_be_allowed(self) -> None:
        """FSD-002.3, R2.02: A flag makes that fine."""
        for name, tool in TOOLS.items():
            if name == "new_run":
                continue
            with self.subTest(name):
                result = run_main(tool, self.folder, "--allow-empty")
                self.assertEqual((result.code, result.errors), (0, ""))

    def test_exit_code_follows_the_findings(self) -> None:
        """FSD-002.4, R2.01: Findings give 1, and none gives 0."""
        write_files(self.folder, GOOD)
        result = run_program(f"{SCRIPTS}/check_links.py", self.folder)
        self.assertEqual(result, Result(0, "0 findings. Checked 2 files, 1 link.\n", ""))
        write_files(self.folder, {"home.md": BROKEN})
        result = run_program(f"{SCRIPTS}/check_links.py", self.folder)
        self.assertEqual((result.code, result.errors), (1, ""))
        self.assertIn("\n\n1 finding. Checked 2 files, 1 link.\n", result.output)
        self.assertEqual(self.check("--allow-empty").code, 1)

    def test_old_python_gets_a_clear_message(self) -> None:
        """FSD-002.6, R2.03: An old Python says what it needs."""
        errors = io.StringIO()
        with (
            contextlib.redirect_stderr(errors),
            mock.patch("sys.argv", ["scripts/check_links.py"]),
            self.assertRaises(SystemExit) as stop,
        ):
            common.stop_old_python((3, 9, 21))
        self.assertEqual(stop.exception.code, 2)
        message = "folderflow needs Python 3.11 or later. This is Python 3.9."
        self.assertEqual(errors.getvalue(), f"check_links.py: error: {message}\n")
        common.stop_old_python((3, 11, 0))
        # An old Python has to understand the files to get that far.
        for path in (ROOT / SCRIPTS).glob("*.py"):
            with self.subTest(path.name):
                code = path.read_text(encoding="utf-8")
                parts = ast.parse(code, feature_version=(3, 8)).body
                places = [
                    number
                    for number, part in enumerate(parts)
                    if ast.unparse(part) == "stop_old_python()"
                    or (isinstance(part, ast.ImportFrom) and part.module == "_common")
                ]
                before = [type(part) for part in parts[: places[0]]]
                allowed = {ast.Expr, ast.Import, ast.ImportFrom, ast.Assign, ast.FunctionDef}
                self.assertLessEqual(set(before), allowed)


class Files(ToolTest):
    """Which files a tool reads, and which it leaves alone."""

    def test_unreadable_file_is_a_finding(self) -> None:
        """FSD-002.5, R2.01: The rest is still checked."""
        write_files(self.folder, {"home.md": BROKEN})
        (self.folder / "old.md").write_bytes("# Café\n".encode("latin-1"))
        with (self.folder / "log.md").open("wb") as file:
            file.truncate(common.BIGGEST_TEXT + 1)
        with (self.folder / "full.md").open("wb") as file:
            file.write(b" " * common.BIGGEST_TEXT)
        result = self.check()
        self.assertEqual(result.code, 1)
        lines = result.output.splitlines()
        self.assertTrue(lines[0].startswith("home.md:1: `prices.md` leads to nothing"))
        self.assertEqual(
            lines[1:3],
            [
                "log.md: this file is over 10 MB, so it wasn't read."
                " Split it, or keep it out of the workspace.",
                "old.md: this file isn't UTF-8 text. Save it again as UTF-8.",
            ],
        )
        self.assertIn("3 findings. Checked 2 files, 1 link.", lines)

    def test_closed_and_odd_files_are_findings(self) -> None:
        """FSD-002.5, R2.01: The rest is checked anyway."""
        write_files(self.folder, {**GOOD, "closed.md": "x", "private/a.md": "x"})
        if not hasattr(os, "mkfifo") or os.getuid() == 0:
            self.skipTest("this needs a system and a user with closed files")
        os.mkfifo(self.folder / "pipe.md")
        (self.folder / "closed.md").chmod(0)
        (self.folder / "private").chmod(0)
        self.addCleanup((self.folder / "private").chmod, 0o700)
        findings = self.check_json()["findings"]
        self.assertEqual(
            [(finding["rule"], finding["path"]) for finding in findings],
            [("read", "closed.md"), ("read", "pipe.md"), ("read", "private")],
        )

    def test_template_folders_are_skipped(self) -> None:
        """FSD-002.10, R2.05: Links in a template don't work there."""
        files = {**GOOD, "kit/templates/a.md": BROKEN, "presets/b.md": BROKEN}
        write_files(self.folder, files)
        result = self.check()
        self.assertEqual(result.code, 0)
        self.assertIn("Skipped (a template folder): kit/templates, presets.", result.output)

    def test_template_folders_can_be_included(self) -> None:
        """FSD-002.10, R2.05: --include-templates checks them."""
        write_files(self.folder, {**GOOD, "kit/templates/a.md": BROKEN})
        result = self.check("--include-templates")
        self.assertEqual(result.code, 1)
        self.assertIn("kit/templates/a.md:1: ", result.output)
        self.assertNotIn("Skipped", result.output)

    def test_shortcuts_are_reported_and_not_followed(self) -> None:
        """FSD-002.11, R2.08: Not even one that leads in a circle."""
        write_files(self.folder, {**GOOD, "notes/a.md": "# A\n"})
        make_shortcut(self.folder / "circle", self.folder)
        make_shortcut(self.folder / "again.md", self.folder / "home.md")
        make_shortcut(self.folder / "gone.md", self.folder / "nothing.md")
        result = self.check()
        self.assertEqual(result.code, 0)
        self.assertIn("Checked 3 files", result.output)
        self.assertIn("Skipped (a shortcut): again.md, circle, gone.md.", result.output)

    def test_repository_inside_is_skipped(self) -> None:
        """FSD-002.12, R2.08: Another project is checked on its own."""
        files = {**GOOD, "other/.git/config": "", "other/a.md": BROKEN}
        write_files(self.folder, {**files, "tree/.git": "gitdir: x\n", "tree/a.md": BROKEN})
        result = self.check()
        self.assertEqual(result.code, 0)
        self.assertIn("Skipped (a git repository of its own): other, tree.", result.output)
        self.assertEqual(self.check(folder=self.folder / "other").code, 1)

    def test_nothing_outside_is_read_or_written(self) -> None:
        """FSD-002.13, R2.08: Whatever a file or a flag says."""
        inside = self.folder / "inside"
        write_files(self.folder, {"secret.md": "# Secret\n", "out/a.md": "# A\n"})
        write_files(inside, {"a.md": "[1](../secret.md#x) [2](/../secret.md) [3](out/a.md#x)\n"})
        make_shortcut(inside / "out", self.folder / "out")
        opened = []

        def note(path: Path) -> str:
            opened.append(path)
            return read_text(path)

        read_text = common.read_text
        with mock.patch.object(common, "read_text", note):
            result = self.check(folder=inside)
        self.assertEqual(opened, [inside / "a.md"])
        self.assertIn("1 link through a shortcut that leads outside", result.output)
        self.assertEqual(result.output.count("leads outside the workspace. Copy"), 2)
        for place in ("../graph.json", str(self.folder / "graph.json"), "out/graph.json"):
            self.assertEqual(self.check("--graph", place, folder=inside).code, 2)
        self.assertEqual(list_names(self.folder), ["inside", "out", "secret.md"])
        self.assertEqual(list_names(self.folder / "out"), ["a.md"])


class Git(ToolTest):
    """Which files are skipped because git ignores them."""

    def test_ignored_files_are_skipped(self) -> None:
        """FSD-002.7, R2.04: They're named, and a flag includes them."""
        with git_repository() as folder:
            files = {".gitignore": "media/\n*.tmp.md\nÜbung.md\n", "media/a.md": BROKEN}
            files |= {"x.tmp.md": BROKEN, "Übung.md": BROKEN, "work/media/b.md": BROKEN}
            write_files(folder, {**GOOD, **files, "work/a.md": "# A\n"})
            result = self.check(folder=folder)
            self.assertEqual(result.code, 0, result.output)
            names = "media, work/media, x.tmp.md, Übung.md"
            self.assertIn(f"Skipped (git ignores it): {names}.", result.output)
            result = self.check("--include-ignored", folder=folder)
            self.assertIn("4 findings.", result.output)
            self.assertNotIn("Skipped", result.output)
            # The workspace can be a folder in the repository.
            result = self.check(folder=folder / "work")
            self.assertEqual(result.code, 0)
            self.assertIn("Skipped (git ignores it): media.", result.output)

    def test_an_ignored_workspace_says_why(self) -> None:
        """FSD-002.3, FSD-002.7: The skipped names show the reason."""
        with git_repository() as folder:
            write_files(folder, {".gitignore": "media/\n", "media/deep/a.md": BROKEN})
            for name in ("media", "media/deep"):
                with self.subTest(name):
                    result = self.check(folder=folder / name)
                    self.assertEqual(result.code, 1)
                    self.assertIn("Skipped (git ignores it): ", result.output)
                    self.assertIn("so nothing was checked", result.errors)

    def test_tracked_files_are_always_checked(self) -> None:
        """FSD-002.7, R2.04: Even if a rule would ignore them."""
        with git_repository() as folder:
            link = "[Prices](../prices.md)\n"
            files = {".gitignore": "media/\n", "media/kept.md": link, "media/not.md": link}
            write_files(folder, files)
            run_git("add", "--force", "media/kept.md")
            result = self.check(folder=folder)
        self.assertIn("media/kept.md:1: ", result.output)
        self.assertIn("1 finding.", result.output)
        self.assertIn("Skipped (git ignores it): media/not.md.", result.output)

    def test_outside_git_nothing_is_skipped(self) -> None:
        """FSD-002.8, R2.04: A .gitignore alone means nothing."""
        write_files(self.folder, {".gitignore": "a.md\n", "a.md": BROKEN})
        result = self.check_json()
        self.assertEqual(len(result["findings"]), 1)
        self.assertEqual((result["skipped"], result["notices"]), ([], []))

    def test_without_git_everything_is_checked(self) -> None:
        """FSD-002.8, R2.04: The tool says that it couldn't ask."""
        with git_repository() as folder:
            write_files(folder, {".gitignore": "a.md\n", "a.md": BROKEN, "b.md": "# B\n"})
            with mock.patch.dict(os.environ, {"PATH": ""}):
                result = self.check(folder=folder)
            self.assertIn("a.md:1: ", result.output)
            self.assertIn("Note: git isn't installed, so files", result.output)
            # A damaged repository, so that git refuses to answer.
            (folder / ".git/config").write_text("[broken", encoding="utf-8")
            result = self.check(folder=folder)
            self.assertIn("a.md:1: ", result.output)
            self.assertIn("Note: git refused to answer, so files", result.output)

    def test_git_settings_cannot_start_a_program(self) -> None:
        """FSD-002.9, R2.08: A folder can't make git run anything."""
        if os.name == "nt":
            self.skipTest("the program in this test is a shell script")
        with git_repository() as folder:
            write_files(folder, {**GOOD, "program": '#!/bin/sh\ntouch "$0.ran"\n'})
            (folder / "program").chmod(0o700)
            run_git("add", ".")
            run_git("config", "core.fsmonitor", str(folder / "program"))
            write_files(folder, {"home.md": "[a](gone.md)\n"})
            self.check(folder=folder)
            self.assertFalse((folder / "program.ran").exists())
            run_git("status")  # the trap works
            self.assertTrue((folder / "program.ran").exists())

    def test_settings_of_the_computer_are_not_passed_on(self) -> None:
        """FSD-002.9: A hook, for example, points git elsewhere."""
        with git_repository() as folder:
            write_files(folder, {".gitignore": "a.md\n", "a.md": BROKEN, "b.md": "# B\n"})
            with mock.patch.dict(os.environ, {"GIT_DIR": str(folder / "nowhere")}):
                result = self.check_json(folder=folder)
        self.assertEqual(result["skipped"], [{"path": "a.md", "reason": "git ignores it"}])
        self.assertEqual(result["notices"], [])

    def test_one_path_that_git_refuses_spoils_nothing(self) -> None:
        """FSD-002.8: The other questions still get their answer."""
        with git_repository() as folder:
            commit = f"160000,{'1' * 40},part"
            run_git("update-index", "--add", "--cacheinfo", commit)  # a submodule
            links = "[1](media/a.mp4) [2](part/b.md) [3](media/c.mp4) [4](gone.md)\n"
            write_files(folder, {".gitignore": "media/\n", "a.md": links})
            result = self.check_json(folder=folder)
        self.assertEqual(result["not_checked"]["ignored"], 2)
        names = [finding["message"].split("`")[1] for finding in result["findings"]]
        self.assertEqual(names, ["gone.md", "part/b.md"])

    def test_git_in_the_workspace_is_not_started(self) -> None:
        """FSD-002.9, FSD-002.13: Only an installed git is asked."""
        name = "git.exe" if os.name == "nt" else "git"
        write_files(self.folder, {name: "#!/bin/sh\n"})
        (self.folder / name).chmod(0o700)
        with contextlib.chdir(self.folder):
            for path in ("", ".", os.pathsep):
                with mock.patch.dict(os.environ, {"PATH": path}):
                    self.assertEqual(common.find_git(), "")


class Output(ToolTest):
    """What a tool prints, and what it writes."""

    def test_names_and_text_in_any_script(self) -> None:
        """FSD-002.14, R2.06: Whatever language the computer uses."""
        folder = ROOT / "tests/fixtures/unicode"
        with mock.patch.dict(os.environ, {"PYTHONIOENCODING": "ascii", "LC_ALL": "C"}):
            result = run_program(f"{SCRIPTS}/check_links.py", folder)
            self.assertEqual(result, Result(0, "0 findings. Checked 7 files, 16 links.\n", ""))
            write_files(self.folder, {"メモ/größe.md": "[価格](価格.md)\n"})
            result = run_program(f"{SCRIPTS}/check_links.py", self.folder)
        self.assertIn(
            "メモ/größe.md:1: `価格.md` leads to nothing: there is no メモ/価格.md.\n",
            result.output,
        )

    def test_text_from_a_file_cannot_change_the_screen(self) -> None:
        """FSD-002.14: Control characters are printed as codes."""
        write_files(self.folder, {"a.md": "[a](<x\x1b[2J\u202e.md>)\n"})
        self.assertIn("`x\\u001b[2J\\u202e.md`", self.check().output)

    def test_output_is_sorted_and_has_forward_slashes(self) -> None:
        """FSD-002.15, R2.07: The same files give the same output."""
        files = {"b.md": BROKEN, "a/z.md": f"\n{BROKEN * 11}", "a/B.md": BROKEN, "a.md": BROKEN}
        write_files(self.folder, files)
        output = self.check().output
        places = [line.partition(": ")[0] for line in output.splitlines()[:14]]
        numbered = [f"a/z.md:{line}" for line in range(2, 13)]
        self.assertEqual(places, ["a.md:1", "a/B.md:1", *numbered, "b.md:1"])
        with mock.patch.object(common.os, "scandir", scan_backwards):
            self.assertEqual(self.check().output, output)

    def test_only_ten_skipped_names_are_shown(self) -> None:
        """FSD-002.10: After ten names it only counts."""
        write_files(self.folder, GOOD | {f"{n:02}/templates/a.md": "" for n in range(12)})
        self.assertIn("09/templates and 2 more.\n", self.check().output)
        self.assertEqual(len(self.check_json()["skipped"]), 12)
        ten = [common.Skipped(str(number), "a shortcut") for number in range(10)]
        self.assertTrue(common.describe_skipped(ten)[0].endswith("8, 9."))

    def test_a_reader_that_stops_early_is_no_crash(self) -> None:
        """FSD-002.4: Such as "head", which reads only a few lines."""
        write_files(self.folder, {"a.md": BROKEN})
        ending, start = os.pipe()
        os.close(ending)
        command = [sys.executable, ROOT / SCRIPTS / "check_links.py", self.folder]
        with os.fdopen(start, "w", encoding="utf-8") as closed:
            done = subprocess.run(command, stdout=closed, stderr=subprocess.PIPE, check=False)
        self.assertEqual((done.returncode, done.stderr), (1, b""))

    def test_names_that_a_computer_mixes_up(self) -> None:
        """FSD-002.14: Capitals and accents, but not two spellings."""
        self.assertEqual(common.fold("\u00c9t\u00e9"), common.fold("e\u0301TE\u0301"))
        self.assertNotEqual(common.fold("Straße"), common.fold("STRASSE"))
        self.assertNotEqual(common.fold("ｎote"), common.fold("note"))

    def test_json_has_the_documented_form(self) -> None:
        """FSD-002.16, R2.07: One object, with the same fields."""
        everything = self.folder / "everything"  # each tool finds something
        page = "> Buy milk\n>\n> [List](list.txt)\n"
        write_files(everything, {"a.md": page, "list.txt": "Buy milk", "kit/templates/a.md": ""})
        run_main(TOOLS["build_listing"], everything, "--collection", ".")
        for name, tool in TOOLS.items():
            with self.subTest(name):
                if name == "new_run":
                    target = self.folder / "for-new-run"
                    write_files(target, {"flow/01-a/BRIEF.md": "# A\n", "kit/templates/a.md": ""})
                    result = run_main(tool, target, "run-1", "--json")
                    expected_skipped = []
                elif name == "status":
                    result = run_main(tool, everything, "--allow-empty", "--json")
                    expected_skipped = [{"path": "kit/templates", "reason": "a template folder"}]
                else:
                    result = run_main(tool, everything, "--json")
                    expected_skipped = [{"path": "kit/templates", "reason": "a template folder"}]
                self.assertEqual(result.errors, "")
                found = json.loads(result.output)
                self.assertEqual((found["tool"], found["format"]), (name, 1))
                self.assertIs(found["ok"], result.code == 0)
                self.assertTrue(all(type(number) is int for number in found["checked"].values()))
                self.assertEqual((found["skipped"], found["notices"]), (expected_skipped, []))
        finding = {
            "rule": "link",
            "path": "a.md",
            "line": 1,
            "message": "`prices.md` leads to nothing: there is no prices.md.",
        }
        broken = self.folder / "broken"
        write_files(broken, {"a.md": BROKEN})
        found = self.check_json(folder=broken)
        self.assertEqual(found["findings"], [finding])
        self.assertEqual(found["checked"], {"files": 1, "links": 1})

    def test_version_is_shown(self) -> None:
        """FSD-002.2: --version prints the version of the skill."""
        for name, tool in TOOLS.items():
            with self.subTest(name):
                result = run_main(tool, "--version")
                expected = Result(0, f"folderflow {common.VERSION}\n", "")
                self.assertEqual(result, expected)

    def test_a_stopped_write_leaves_the_old_file(self) -> None:
        """FSD-002.18, R4.03: Nobody ever finds half a file."""
        place = self.folder / "links.json"
        common.write_text(place, "old\n")
        for stopped in (KeyboardInterrupt, OSError):
            with (
                mock.patch.object(common.os, "replace", side_effect=stopped),
                self.assertRaises(stopped),
            ):
                common.write_text(place, "new\n")
            self.assertEqual(list_names(self.folder), ["links.json"])
            self.assertEqual(place.read_bytes(), b"old\n")
        common.write_text(place, "new\n")
        self.assertEqual(place.read_bytes(), b"new\n")

    def test_odd_files_do_not_slow_it_down(self) -> None:
        """FSD-002.19, R2.08: Half-open marks cost no extra time."""
        pieces = ["<a ", "<!--", "<a b='", "[", "![", "[a](", "[a](<", "`a``", "> ", "- "]
        pieces += ["|a", "# [", "[a]: b\n", "a\n=\n", "\\", "*a _b ", "(", "[a][", "&"]
        for name, tool in TOOLS.items():
            if name == "new_run":
                continue
            for piece in pieces:
                write_files(self.folder, {"odd.md": (piece * 60_000)[:60_000]})
                with self.subTest(name, piece=piece):
                    start = time.process_time()
                    run_main(tool, self.folder)
                    # It takes less than a second. The rest is for slow
                    # computers. What we fear would take a minute.
                    self.assertLess(time.process_time() - start, 5)


class Flows(ToolTest):
    """Stages, briefs, gates, and folders that are left out."""

    def test_a_flow_has_a_brief_or_is_called_flow(self) -> None:
        """R1.03: Numbered folders alone don't make a flow."""
        files = ["flow/02-b/notes.md", "flow/01-a/notes.md", "outreach/01-find/BRIEF.md"]
        files += ["photos/01-spring/list.md", "runs/2027-w01/01-a/BRIEF.md"]
        write_files(self.folder, dict.fromkeys(files, ""))
        found = common.find_flows(common.Workspace(str(self.folder)))
        self.assertEqual(found, {"flow": ["01-a", "02-b"], "outreach": ["01-find"]})

    def test_a_stage_without_files_is_seen(self) -> None:
        """R1.03: An empty folder can be a stage too."""
        write_files(self.folder, {"flow/01-a/BRIEF.md": ""})
        (self.folder / "flow" / "02-b").mkdir()
        found = common.find_flows(common.Workspace(str(self.folder)))
        self.assertEqual(found, {"flow": ["01-a", "02-b"]})

    def test_workspaces_inside_are_left_out(self) -> None:
        """R2.08: Each one is named once, with everything in it."""
        files = ["AGENTS.md", "a/AGENTS.md", "a/b/AGENTS.md", "ab/x.md"]
        write_files(self.folder, dict.fromkeys(files, ""))
        found = common.Workspace(str(self.folder))
        found.skip_inner_workspaces()
        self.assertEqual(found.files, ["AGENTS.md", "ab/x.md"])
        self.assertEqual(found.folders, ["ab"])
        self.assertEqual(found.skipped, [common.Skipped("a", "a workspace of its own")])

    def test_only_the_links_of_one_part_are_found(self) -> None:
        """R6.03: A smaller heading doesn't end the part."""
        page = common.read_page(
            "[a](a)\n\n## Reads\n\n- [b](b)\n\n### More\n\n- [c](c)\n\n## Does\n\n- [d](d)\n"
        )
        self.assertEqual([link.target for link in common.find_links(page, "Reads")], ["b", "c"])
        self.assertEqual([link.target for link in common.find_links(page, "Does")], ["d"])
        self.assertEqual(common.find_links(page, "Writes"), [])

    def test_where_a_link_leads(self) -> None:
        """R6.03: From the top, and nowhere if it's outside."""
        for target, place in {
            "../../kit/a%20b.md#part": "kit/a b.md",
            "../../clients/": "clients/",
            "/kit/voice.md": "kit/voice.md",
            "#part": "flow/01-a/BRIEF.md",
            "../../../else.md": "",
            "https://example.com/a": "",
            "C:/a.md": "",
        }.items():
            with self.subTest(target):
                link = common.Link(1, "", target)
                self.assertEqual(common.find_place("flow/01-a/BRIEF.md", link), place)

    def test_who_checks(self) -> None:
        """R1.05: The first item says it, and nothing else does."""
        for items, checker in {
            "- Checker: person\n- It's short.": "person",
            "- Checker: script": "script",
            "* Checker: model.": "model",
            "- Checker: Kai": "",
            "- Checker: person or script": "",
            "- It's short.\n- Checker: person": "",
            "Checker: person": "",
        }.items():
            with self.subTest(items):
                page = common.read_page(f"## Gate\n\n{items}\n")
                self.assertEqual(common.read_checker(page), checker)

    def test_first_line_of_a_verdict(self) -> None:
        """R1.05: Only the two exact forms count."""
        for text, verdict in {
            "pass": ("pass", ""),
            "pass  \n\nChecked by Kai.": ("pass", ""),
            "fail: too long \n": ("fail", "too long"),
            "PASS": ("unclear", ""),
            "passed": ("unclear", ""),
            "pass, with a comment": ("unclear", ""),
            " pass": ("unclear", ""),
            "fail": ("unclear", ""),
            "fail: ": ("unclear", ""),
            "\npass": ("unclear", ""),
            "": ("unclear", ""),
        }.items():
            with self.subTest(text):
                self.assertEqual(common.read_verdict(text), verdict)

    def test_shared_block_kinds_and_list_ranges(self) -> None:
        """FSD-006.5, FSD-006.7: block kinds and list ranges match."""
        text = "# Title\n\n| A |\n|---|\n| b |\n\n## Reads\n\n- one\n  two\n"
        page = common.read_page(text)
        kinds = [(block.line, block.kind) for block in common.split_blocks(page.lines)]
        self.assertIn((1, "heading"), kinds)
        self.assertIn((3, "table-head"), kinds)
        self.assertIn((4, "table-rule"), kinds)
        self.assertIn((5, "table-row"), kinds)
        self.assertEqual(common.read_list_ranges(page, "Reads"), [(9, 10, "one\ntwo")])
        self.assertEqual(common.read_list_ranges(page, "Missing"), [])

    def test_shared_find_runs_and_choose_flow(self) -> None:
        """FSD-006.13, FSD-007.9: Both tools see the same runs."""
        write_files(
            self.folder,
            {
                "flow/01-a/BRIEF.md": "# A\n",
                "runs/r1/01-a/out.md": "x\n",
                "runs/r2/inputs/in.md": "y\n",
            },
        )
        ws = common.Workspace(str(self.folder))
        runs = common.find_runs(ws)
        self.assertEqual(runs.begun, ["runs/r1"])
        self.assertEqual(runs.not_begun, ["runs/r2"])
        self.assertEqual(runs.stages, {"runs/r1": ["01-a"]})
        self.assertEqual(runs.with_files, {("runs/r1", "01-a"), ("runs/r2", "inputs")})
        flows = common.find_flows(ws)
        self.assertEqual(common.choose_flow(None, flows), ("flow", ""))
        missing = common.RunRecord("nope", [], [])
        self.assertEqual(common.choose_flow(missing, flows), (None, "missing"))
        two_flows = {"a": ["01-x"], "b": ["01-y"]}
        self.assertEqual(common.choose_flow(None, two_flows), (None, "unclear"))


class Headers(unittest.TestCase):
    """The header at the top of a file."""

    def test_header_values(self) -> None:
        """FSD-002.17, R2.06: Values are text, or None if longer."""
        text = """---
stage: Sent
Größe: "12: 30"
名前: 'It "works"'
date: 2026-12-24
site: https://example.com/#top
empty:
# a remark

tags: [a, b]
people:
  - Kai
  - Mina
notes: >
  Longer text
quoted: "a \\" b"
twice: 'it''s'
---
# Title
"""
        header = common.read_header(text)
        expected = {
            "stage": "Sent",
            "Größe": "12: 30",
            "名前": 'It "works"',
            "date": "2026-12-24",
            "site": "https://example.com/#top",
            "empty": "",
            "tags": None,
            "people": None,
            "notes": None,
            "quoted": None,
            "twice": None,
        }
        self.assertEqual(header, (expected, 18, []))
        self.assertEqual(common.read_header("# No header\n\n---\n"), ({}, 0, []))

    def test_broken_headers_are_findings(self) -> None:
        """FSD-002.17, R2.06: Each one is named, with its line."""
        samples = {
            "a: b\n": (1, "never ends"),
            "a:\tb\n---\n": (2, "has a tab"),
            "a: b\nc\n---\n": (3, "isn't `name: value`"),
            "a: '\n---\n": (2, "starts with a quotation mark"),
            "a:b\n---\n": (2, "isn't `name: value`"),
            "a: b\na: c\n---\n": (3, "has `a` twice"),
            'a: "b\n---\n': (2, "starts with a quotation mark"),
            "a: b: c\n---\n": (2, "needs quotes"),
            "a: @b\n---\n": (2, "needs quotes"),
            "a: b # c\n---\n": (2, "needs quotes"),
        }
        for text, (line, words) in samples.items():
            with self.subTest(text):
                problems = common.read_header(f"---\n{text}").problems
                self.assertEqual([number for number, _ in problems], [line])
                self.assertIn(words, problems[0][1])


@contextlib.contextmanager
def scan_backwards(folder: Path) -> list[os.DirEntry]:
    """List a folder in another order, as another system might."""
    with REAL_SCANDIR(folder) as entries:
        yield sorted(entries, key=lambda entry: entry.name, reverse=True)


REAL_SCANDIR = os.scandir


if __name__ == "__main__":
    unittest.main()
