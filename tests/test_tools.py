"""Tests of the scripts in tools/."""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from helpers import (
    Result,
    git_repository,
    load_script,
    run_git,
    run_main,
    run_program,
    write_files,
)

build_traceability = load_script("tools/build_traceability.py")
check_commits = load_script("tools/check_commits.py")
run_checks = load_script("tools/run_checks.py")

SIGNED = "\n\nSigned-off-by: Sam Rivera <sam@example.com>"

# A tiny project: one spec, and one requirement that has none.
PAGES = {
    "CHANGELOG.md": "## [Unreleased]\n",
    "docs/requirements/requirements.md": """\
| ID | Requirement | Priority | Release | Check |
|---|---|---|---|---|
| R1.01 | It counts apples. | M | v0.1.0 | test |
| R1.02 | It counts pears. | S | v0.2.0 | test |
| R1.03 | People like it. | M | v0.1.0 | review |

| Priority | Means |
|---|---|
| M | It has to be there |
""",
    "docs/requirements/traceability.md": f"""\
# Traceability

{build_traceability.TABLE_START}
{build_traceability.TABLE_END}

## Requirements without a spec

| Requirement | Why it has no spec | What checks it |
|---|---|---|
| R1.03 | It's a matter of taste | A person |
""",
    "docs/specs/fsd/FSD-001-fruit.md": """\
| ID | Statement | Requirement |
|---|---|---|
| FSD-001.1 | It counts red apples. | R1.01 |
| FSD-001.2 | It counts green apples. | R1.01 |
| FSD-001.3 | It counts pears. | R1.02 |

## 7. Tests

All in `tests/test_fruit.py`.

| Statement | Test |
|---|---|
| FSD-001.1 to FSD-001.2 | `test_apples_are_counted`; WT-01 |
| FSD-001.3 | With v0.2.0: `test_pears_are_counted` |

| ID | Open question |
|---|---|
| Q1 | Is a tomato a fruit? |
""",
    "docs/specs/test-plan-v0.1.md": """\
| ID | What happens |
|---|---|
| WT-01 | Someone counts apples |
""",
    "tests/test_fruit.py": '''\
def test_apples_are_counted():
    """FSD-001.1, FSD-001.2: apples are counted."""
''',
}
TABLE = """\
| R-ID | Priority | Spec | Tests | Release |
|---|---|---|---|---|
| R1.01 | M | [FSD-001](../specs/fsd/FSD-001-fruit.md): 1–2 \
| [test_fruit.py](../../tests/test_fruit.py), WT-01 | v0.1.0 |
| R1.02 | S | [FSD-001](../specs/fsd/FSD-001-fruit.md): 3 | planned | v0.2.0 |
| R1.03 | M | none | a person | v0.1.0 |

**3 requirements:** 2 for v0.1.0, 1 for v0.2.0.

**3 statements in the specs:** 2 tested, 0 for people to check, 1 with tests still planned."""


def commit(message: str, *options: str) -> None:
    """Make a commit that changes no file."""
    run_git("commit", "--quiet", "--allow-empty", *options, f"--message={message}")


class Titles(unittest.TestCase):
    def test_titles_in_our_format_pass(self) -> None:
        """R9.07: a title that follows the rules passes."""
        for title in (
            "docs: explain the backup step",
            "fix(check-links): find links inside headings",
            "feat(video)!: rename the first stage",
            "test: " + "a" * 65,
            "test: " + "a" * 65 + " (#1234)",
        ):
            with self.subTest(title=title):
                self.assertEqual(check_commits.find_title_problems(title), [])

    def test_other_titles_fail(self) -> None:
        """R9.07: a title that breaks a rule fails, with the reason."""
        for title, reason in (
            ("", "look like"),
            ("Update README.md", "look like"),
            ('Revert "docs: explain the backup step"', "look like"),
            ("docs:explain the backup step", "look like"),
            ("docs: ", "look like"),
            ("Docs: explain the backup step", "types"),
            ("feature: add a preset", "types"),
            ("docs: Explain the backup step", "lowercase"),
            ("docs: explain the backup step.", "full stop"),
            ("test: " + "a" * 66, "72 characters"),
        ):
            with self.subTest(title=title):
                problems = check_commits.find_title_problems(title)
                self.assertEqual(len(problems), 1)
                self.assertIn(reason, problems[0])

    def test_the_line_below_a_title_is_empty(self) -> None:
        """R9.07: git reads a second line as part of the title."""
        self.assertEqual(check_commits.find_message_problems("docs: a\n\nWhy."), [])
        self.assertEqual(len(check_commits.find_message_problems("docs: a\nWhy.")), 1)

    def test_breaking_changes_are_announced_twice(self) -> None:
        """R9.07: neither the "!" nor the text below it is enough."""
        text = "\n\nBREAKING CHANGE: rename your files."
        for message, problems in (
            (f"feat!: rename the verdict file{text}", 0),
            ("feat!: rename the verdict file", 1),
            (f"feat: rename the verdict file{text}", 1),
        ):
            with self.subTest(message=message):
                self.assertEqual(len(check_commits.find_message_problems(message)), problems)


class SignOffs(unittest.TestCase):
    def check(self, message: str, *options: str) -> str:
        """Commit a message, and return what the script prints."""
        with git_repository():
            commit(message, *options)
            result = run_main(check_commits, "HEAD")
        self.assertEqual(result.code, 0 if "Findings: 0." in result.output else 1)
        return result.output

    def test_the_author_or_the_committer_signs_off(self) -> None:
        """R9.07: either of the two can certify a commit."""
        self.assertIn("Findings: 0.", self.check(f"docs: a{SIGNED}"))
        self.assertIn(
            "Findings: 0.", self.check(f"docs: a{SIGNED}", "--author=Kim <k@example.com>")
        )
        by_kim = "docs: a\n\nSigned-off-by: Kim <K@Example.com>"
        self.assertIn("Findings: 0.", self.check(by_kim, "--author=Kim <k@example.com>"))

    def test_a_missing_sign_off_fails(self) -> None:
        """R9.07: the message shows the line that has to be there."""
        output = self.check("docs: a")
        self.assertIn("Findings: 1.", output)
        self.assertIn("Only a person can add it", output)
        self.assertIn("Signed-off-by: Sam Rivera <sam@example.com>", output)

    def test_a_sign_off_by_someone_else_fails(self) -> None:
        """R9.07: nobody can certify another person's commit."""
        output = self.check("docs: a\n\nSigned-off-by: Kim <kim@example.com>")
        self.assertIn("from kim@example.com, but", output)

    def test_a_merged_pull_request_passes(self) -> None:
        """R9.07: GitHub puts the lines of all commits into one text."""
        merged = f"docs: a (#7)\n\n* docs: b{SIGNED}\n\n* docs: c{SIGNED}\n\nCo-authored-by: Kim"
        self.assertIn("Findings: 0.", self.check(merged))


class Branches(unittest.TestCase):
    def test_only_the_branch_is_checked(self) -> None:
        """R9.07: what's already on main isn't checked again."""
        with git_repository():
            commit("An old title")
            run_git("switch", "--quiet", "--create", "docs/backup-step")
            commit(f"docs: explain the backup step{SIGNED}")
            good = run_main(check_commits)
            commit("Another title")
            bad = run_main(check_commits)
        self.assertEqual((good.code, good.output), (0, "Findings: 0. Commits checked: 1.\n"))
        self.assertEqual(bad.code, 1)
        self.assertIn("Findings: 2. Commits checked: 2.", bad.output)
        self.assertNotIn("An old title", bad.output)

    def test_merge_commits_are_counted_and_not_checked(self) -> None:
        """R9.07: git writes the titles of merges by itself."""
        with git_repository():
            commit(f"docs: a{SIGNED}")
            run_git("switch", "--quiet", "--create", "docs/b")
            commit(f"docs: b{SIGNED}")
            run_git("switch", "--quiet", "main")
            commit(f"docs: c{SIGNED}")
            run_git("merge", "--quiet", "--no-ff", "--message=Merge docs/b", "docs/b")
            result = run_main(check_commits, "HEAD")
        self.assertEqual(result.code, 0, result.output)
        self.assertIn("Commits checked: 3.\nMerge commits, not checked: 1.", result.output)

    def test_no_commits_is_a_failure(self) -> None:
        """R9.07: a check that looked at nothing doesn't pass."""
        with git_repository():
            commit(f"docs: a{SIGNED}")
            result = run_main(check_commits)
        self.assertEqual((result.code, result.output), (1, ""))
        self.assertIn("nothing was checked", result.errors)

    def test_the_title_of_the_pull_request_is_checked(self) -> None:
        """R9.07: GitHub can turn it into the title on main."""
        with git_repository():
            commit(f"docs: a{SIGNED}")
            good = run_main(check_commits, "HEAD", "--title=docs: explain the backup step")
            bad = run_main(check_commits, "HEAD", "--title=Update README.md")
            empty = run_main(check_commits, "HEAD", "--title=")
        self.assertEqual((good.code, bad.code, empty.code), (0, 1, 1))
        self.assertIn("pull request 'Update README.md': ", bad.output)

    def test_wrong_use_stops(self) -> None:
        """R9.07: a range that isn't one never counts as checked."""
        with git_repository() as folder:
            commit(f"docs: a{SIGNED}")
            unknown = run_main(check_commits, "nope..HEAD")
            option = run_main(check_commits, "--", "--output=surprise.txt")
            short = run_main(check_commits, "HEAD", "--ti=docs: a")
            written = (folder / "surprise.txt").exists()
            with mock.patch.dict(os.environ, {"PATH": ""}):
                no_git = run_main(check_commits, "HEAD")
        self.assertEqual((unknown.code, option.code, short.code, no_git.code), (2, 2, 2, 2))
        self.assertIn("'nope..HEAD'", unknown.errors)
        self.assertIn("git isn't installed", no_git.errors)
        self.assertFalse(written)

    def test_names_in_any_script_are_printed(self) -> None:
        """R9.07: it works whatever language the system uses."""
        with git_repository():
            commit("Añade una guía", "--author=রাজু <raju@example.com>")
            result = run_program("tools/check_commits.py", "HEAD")
        self.assertEqual((result.code, result.errors), (1, ""))
        self.assertIn("'Añade una guía'", result.output)
        self.assertIn("Signed-off-by: রাজু <raju@example.com>", result.output)


class Traceability(unittest.TestCase):
    def setUp(self) -> None:
        """Write the tiny project into a temporary folder."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.page = self.root / build_traceability.TABLE_PAGE
        write_files(self.root, PAGES)

    def replace(self, page: str, old: str, new: str) -> None:
        """Change a few words on one of the pages."""
        text = (self.root / page).read_text(encoding="utf-8")
        self.assertIn(old, text)
        write_files(self.root, {page: text.replace(old, new)})

    def assert_stops(self, reason: str) -> None:
        """Fail unless the script stops for this reason only."""
        before = self.page.read_bytes()
        result = run_main(build_traceability, self.root)
        self.assertEqual(result.code, 1)
        finding, *count = result.output.splitlines()
        self.assertIn(reason, finding)
        self.assertIn(count, ([], ["Gaps: 1. The table stays as it was."]))
        self.assertEqual(self.page.read_bytes(), before)

    def test_a_project_without_gaps_gets_its_table(self) -> None:
        """R9.03: the table is new, and the rest of the page stays."""
        result = run_main(build_traceability, self.root)
        self.assertEqual(result.code, 0, result.output)
        self.assertIn("no gaps. Wrote the new table.", result.output)
        start, end = build_traceability.TABLE_START, build_traceability.TABLE_END
        old = PAGES[build_traceability.TABLE_PAGE]
        new = old.replace(f"{start}\n{end}", f"{start}\n\n{TABLE}\n\n{end}")
        self.assertEqual(self.page.read_bytes(), new.encode())
        self.assertEqual(
            sorted(self.page.parent.iterdir()), [self.page.with_stem("requirements"), self.page]
        )

    def test_check_compares_and_writes_nothing(self) -> None:
        """R9.03: an old table fails, and a new one passes."""
        before = self.page.read_bytes()
        old = run_main(build_traceability, self.root, "--check")
        self.assertEqual((old.code, self.page.read_bytes()), (1, before))
        self.assertIn("out of date", old.output)
        run_main(build_traceability, self.root)
        new = run_main(build_traceability, self.root, "--check")
        self.assertEqual(new.code, 0, new.output)
        self.assertIn("no gaps, and the table is up to date.", new.output)

    def test_ranges_are_written_out(self) -> None:
        """R9.03: nothing between "A to B" is lost, nor A or B."""
        for text, ids in (
            ("R1.09 to R1.11", ["R1.09", "R1.10", "R1.11"]),
            ("FSD-001.9 to FSD-001.10; WT-01", ["FSD-001.9", "FSD-001.10", "WT-01"]),
            ("R1.03 to R1.01", ["R1.03", "R1.01"]),
            ("R1.01 to R2.03", ["R1.01", "R2.03"]),
        ):
            with self.subTest(text=text):
                self.assertEqual(build_traceability.read_ids(text), ids)

    def test_a_requirement_needs_a_spec_or_a_reason(self) -> None:
        """R9.03: having neither is a gap, and so is having both."""
        self.replace("docs/requirements/traceability.md", "| R1.03 |", "| R1.02, R1.03 |")
        self.assert_stops("R1.02 has a spec")
        self.replace("docs/requirements/traceability.md", "| R1.02, R1.03 |", "| none |")
        self.assert_stops("no spec has a statement for R1.03")

    def test_a_statement_needs_a_requirement(self) -> None:
        """R9.03: a link to a page will do, and an empty cell won't."""
        spec = "docs/specs/fsd/FSD-001-fruit.md"
        self.replace(spec, "pears. | R1.02 |", "pears. | R1.02 |\n| FSD-001.4 | It's safe. |  |")
        self.replace(spec, "| FSD-001.3 | With", "| FSD-001.4 | WT-01 |\n| FSD-001.3 | With")
        self.assert_stops("FSD-001.4 belongs to no requirement")
        self.replace(spec, "It's safe. |  |", "It's safe. | [Security](../security.md) |")
        self.assertEqual(run_main(build_traceability, self.root).code, 0)

    def test_a_statement_needs_a_proof(self) -> None:
        """R9.03: a missing row is a gap, and so is an empty promise."""
        spec = "docs/specs/fsd/FSD-001-fruit.md"
        row = "| FSD-001.3 | With v0.2.0: `test_pears_are_counted` |\n"
        self.replace(spec, row, "| FSD-001.3 | Later |\n")
        self.assert_stops("nothing here can show that FSD-001.3 works")
        self.replace(spec, "| FSD-001.3 | Later |\n", "")
        self.assert_stops("FSD-001.3 isn't in the spec's table of tests")

    def test_a_test_says_what_it_proves(self) -> None:
        """R9.03: its docstring starts with an ID and a colon."""
        for docstring in ('"""Apples are counted."""', '"""R1.01 is done."""', "pass"):
            with self.subTest(docstring=docstring):
                code = f"def test_more():\n    {docstring}\n"
                write_files(self.root, {"tests/test_more.py": code})
                self.assert_stops("tests/test_more.py:1: test_more doesn't say what it proves")

    def test_an_unknown_id_is_a_gap(self) -> None:
        """R9.03: every ID has to lead somewhere, wherever it stands."""
        for page, old, new, unknown in (
            ("tests/test_fruit.py", '"""FSD', '"""R1.09, FSD', "R1.09"),
            ("docs/specs/fsd/FSD-001-fruit.md", "WT-01", "WT-02", "WT-02"),
            ("docs/specs/fsd/FSD-001-fruit.md", "| R1.02 |", "| R1.02, R1.08 |", "R1.08"),
            ("docs/requirements/traceability.md", "| R1.03 |", "| R1.03 to R1.04 |", "R1.04"),
        ):
            with self.subTest(unknown=unknown):
                write_files(self.root, PAGES)
                self.replace(page, old, new)
                self.assert_stops(f"there's no {unknown}.")

    def test_an_id_in_two_places_is_a_gap(self) -> None:
        """R9.03: an ID stands for one thing."""
        self.replace("docs/requirements/requirements.md", "| R1.03 | P", "| R1.01 | P")
        self.replace("docs/requirements/traceability.md", "| R1.03 |", "| none |")
        self.assert_stops("requirements.md:5: R1.01 is already at docs/requirements/")

    def test_a_forgotten_test_is_a_gap(self) -> None:
        """R9.03: all tests that a spec names are there, or none yet."""
        spec = "docs/specs/fsd/FSD-001-fruit.md"
        self.replace(
            spec, "`test_apples_are_counted`", "`test_apples_are_counted`, `test_no_apples`"
        )
        self.replace(spec, "FSD-001.1 to FSD-001.2 |", "FSD-001.1 |")
        self.replace(spec, "| FSD-001.3 | With", "| FSD-001.2 | WT-01 |\n| FSD-001.3 | With")
        self.assert_stops("FSD-001.1 needs test_no_apples in tests/test_fruit.py")

    def test_a_spec_can_leave_the_file_open(self) -> None:
        """R9.03: then its tests can stand in any file."""
        spec = "docs/specs/fsd/FSD-001-fruit.md"
        self.replace(spec, "All in `tests/test_fruit.py`.", "Some of them come later.")
        self.replace(spec, "## 7. Tests", "Like `tests/test_nuts.py`.\n\n## 7. Tests")
        result = run_main(build_traceability, self.root)
        self.assertEqual(result.code, 0, result.output)

    def test_planned_tests_can_wait_for_their_release(self) -> None:
        """R9.03: once a version is out, its tests have to be there."""
        write_files(self.root, {"CHANGELOG.md": "## [0.1.0] - 2027-02-26\n"})
        self.assertEqual(run_main(build_traceability, self.root).code, 0)
        write_files(self.root, {"CHANGELOG.md": "## [0.2.0] - 2027-03-26\n"})
        self.assert_stops("FSD-001.3 needs test_pears_are_counted in tests/test_fruit.py")

    def test_a_release_without_a_spec_needs_a_test(self) -> None:
        """R9.03: "a test" as the only proof can't stay a promise."""
        self.replace("docs/requirements/traceability.md", "| A person |", "| Tests |")
        self.assertEqual(run_main(build_traceability, self.root).code, 0)
        self.assertIn("| R1.03 | M | none | planned |", self.page.read_text(encoding="utf-8"))
        write_files(self.root, {"CHANGELOG.md": "## [0.1.0] - 2027-02-26\n"})
        self.assert_stops("R1.03 needs a test")

    def test_code_blocks_are_not_tables(self) -> None:
        """R9.03: an example in a page doesn't count."""
        example = "\n````text\n```\n| ID | Requirement | Priority | Release | Check |\n"
        example += "|---|---|---|---|---|\n| R9.99 | An example | M | v0.1.0 | test |\n````\n"
        page = "docs/requirements/requirements.md"
        write_files(self.root, {page: PAGES[page] + example})
        self.assertEqual(run_main(build_traceability, self.root).code, 0)

    def test_pages_it_cannot_read_stop_it(self) -> None:
        """R9.03: what the script can't read is never complete."""
        for page, old, new, reason in (
            ("docs/requirements/requirements.md", "| ID |", "| Number |", "called 'ID'"),
            ("docs/requirements/requirements.md", "apples. |", "apples | pears. |", "6 cells"),
            (
                "docs/requirements/requirements.md",
                "| v0.2.0 |",
                "| soon |",
                "has to be like v0.1.0",
            ),
            ("docs/requirements/traceability.md", "Table: end.", "End.", "start and end"),
            ("tests/test_fruit.py", "):", ")", "tests/test_fruit.py:1: Python can't read this"),
        ):
            with self.subTest(reason=reason):
                write_files(self.root, PAGES)
                self.replace(page, old, new)
                self.assert_stops(reason)
        write_files(self.root, PAGES)
        (self.root / "CHANGELOG.md").write_bytes(b"\xff\xfe")
        self.assert_stops("CHANGELOG.md: this isn't UTF-8 text")

    def test_a_page_it_cannot_write_stops_it(self) -> None:
        """R9.03: it says so, and the old table stays."""
        before = self.page.read_bytes()
        # A folder is in the way of the temporary file.
        self.page.with_name("traceability.md.new").mkdir()
        result = run_main(build_traceability, self.root)
        self.assertEqual((result.code, self.page.read_bytes()), (2, before))
        self.assertIn("traceability.md can't be written", result.errors)

    def test_nothing_to_check_is_a_failure(self) -> None:
        """R9.03: without requirements, or a project, it fails."""
        short_flag = run_main(build_traceability, self.root, "--che")
        no_project = run_main(build_traceability, self.root / "docs")
        self.assertEqual((short_flag.code, no_project.code), (2, 2))
        self.assertIn("requirements.md", no_project.errors)
        write_files(self.root, {"docs/requirements/requirements.md": "# Requirements\n"})
        no_requirements = run_main(build_traceability, self.root)
        self.assertEqual(no_requirements.code, 1)
        self.assertIn("nothing was checked", no_requirements.errors)


class LocalChecks(unittest.TestCase):
    """None of these starts Docker, so they also run without it."""

    def run_with(self, **codes: int) -> tuple[Result, list[tuple[str, ...]]]:
        """Run the script with a stand-in that fails where we say so."""
        calls = []

        def answer(*arguments: str) -> subprocess.CompletedProcess[str]:
            calls.append(arguments)
            line = " ".join(arguments)
            code = next((code for word, code in codes.items() if word in line), 0)
            return subprocess.CompletedProcess(arguments, code, f"code {code}\n")

        with (
            tempfile.TemporaryDirectory() as folder,
            mock.patch.object(run_checks, "ROOT", Path(folder)),
            mock.patch.object(run_checks, "run_docker", answer),
        ):
            Path(folder, ".git").mkdir()
            return run_main(run_checks), calls

    def test_every_check_runs_and_passes(self) -> None:
        """R8.01: the last lines say how many, and what's left out."""
        result, calls = self.run_with()
        self.assertEqual(result.code, 0, result.errors)
        self.assertIn(f"Checks: {len(run_checks.CHECKS)}. Failed: 0.", result.output)
        self.assertNotIn("FAILED", result.output)
        self.assertIn("Nothing was tested on Windows or macOS.", result.output)
        started = [call for call in calls if call[0] == "run"]
        self.assertEqual(len(started), len(run_checks.CHECKS))
        for call in started:
            self.assertIn("--network=none", call)
            self.assertTrue(any(part.endswith(":/project:ro") for part in call))
            self.assertEqual(any("--user=" in part for part in call), hasattr(os, "getuid"))

    def test_every_image_gets_its_own_python(self) -> None:
        """R2.03: a result says "Python 3.11" only if it was 3.11."""
        _, calls = self.run_with()
        built = {call[-3]: call[2:-3] for call in calls if call[0] == "build"}
        expected = {
            f"--tag=folderflow-checks:{python}": ("--target=tests", f"--build-arg=PYTHON={python}")
            for python in run_checks.PYTHONS
        }
        expected["--tag=folderflow-checks:tools"] = ("--target=tools",)
        self.assertEqual(built, expected)
        used = [check.image for check in run_checks.CHECKS if check.name.startswith("Tests")]
        self.assertEqual(used, [f"folderflow-checks:{python}" for python in run_checks.PYTHONS])

    def test_one_failed_check_is_enough(self) -> None:
        """R8.01: its output is shown, and the others still run."""
        result, _ = self.run_with(validate=1)
        self.assertEqual(result.code, 1)
        self.assertIn("FAILED  Skill format\n\ncode 1\n", result.output)
        self.assertIn("Failed: 1.", result.output)

    def test_a_check_that_never_ran_is_not_a_result(self) -> None:
        """R8.01: Docker is off, can't build, or can't start one."""
        for word, code, reason in (
            ("version", 1, "Is it running?"),
            ("build", 1, "couldn't build"),
            ("validate", 125, "couldn't start 'Skill format'"),
        ):
            with self.subTest(word=word):
                result, _ = self.run_with(**{word: code})
                self.assertEqual(result.code, 2)
                self.assertIn(reason, result.errors)
                self.assertNotIn("Failed:", result.output)

    def test_what_is_missing_is_named(self) -> None:
        """R8.01: Docker, or the folder where git keeps its data."""
        with (
            tempfile.TemporaryDirectory() as folder,
            mock.patch.object(run_checks, "ROOT", Path(folder)),
            mock.patch.object(run_checks, "run_docker", side_effect=FileNotFoundError),
        ):
            result = run_main(run_checks)
            self.assertEqual((result.code, "git repository" in result.errors), (2, True))
            Path(folder, ".git").mkdir()
            result = run_main(run_checks)
            self.assertEqual((result.code, "isn't installed" in result.errors), (2, True))
        self.assertEqual(run_main(run_checks, "--unknown").code, 2)
