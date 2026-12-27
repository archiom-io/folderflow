"""Tests that this repository keeps its own rules.

A rule that takes some logic to check is also tried on a sample that
breaks it, because a check that never fails proves nothing.
"""

import ast
import re
import sys
import tempfile
import tomllib
import unittest
import zipfile
from pathlib import Path
from unittest import mock

from helpers import ROOT, git_repository, load_script, run_git, run_main, write_files

SKILL = ROOT / "skills/folderflow"
CHECKOUT = "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1"

# Every other file has to be text, so that people can review it.
PICTURES = (".gif", ".jpeg", ".jpg", ".png", ".webp")

# People can't see these characters, but an AI agent reads them. After
# the control characters come those that Unicode 18.0 lists as "default
# ignorable" in DerivedCoreProperties.txt.
INVISIBLE = re.compile(
    "[\x00-\x08\x0b-\x1f\x7f-\x9f"
    "\xad\u034f\u061c\u115f\u1160\u17b4\u17b5\u180b-\u180f\u200b-\u200f\u202a-\u202e"
    "\u2060-\u206f\u3164\ufe00-\ufe0f\ufeff\uffa0\ufff0-\ufff8"
    "\U0001bca0-\U0001bca3\U0001d173-\U0001d17a\U000e0000-\U000e0fff]"
)

# The best-known ones. Google and Microsoft aren't here, because the
# skill may have to mention their document apps. Reviewers look, too.
AGENT = re.compile(
    r"\b(Claude|ChatGPT|Codex|Copilot|Cursor|Grok|Gemini|Antigravity|OpenCode|OpenClaw|Hermes"
    r"|Anthropic|OpenAI|xAI)\b",
    re.IGNORECASE,
)


def read(path: str) -> str:
    """Return the text of one of the project's files."""
    return (ROOT / path).read_text(encoding="utf-8")


def list_files(ending: str = "") -> list[str]:
    """Return the files in git and the new ones, without pictures."""
    options = ("-z", "--cached", "--others", "--exclude-standard")
    names = run_git("-C", str(ROOT), "ls-files", *options).split("\0")
    names = [name for name in names if not name.lower().endswith(PICTURES)]
    return sorted(name for name in names if name.endswith(ending) and (ROOT / name).is_file())


def find_foreign_imports(code: str, own: set[str]) -> list[str]:
    """Return the imported modules that don't come with Python."""
    names = []
    for part in ast.walk(ast.parse(code)):
        if isinstance(part, ast.Import):
            names += [name.name for name in part.names]
        elif isinstance(part, ast.ImportFrom):
            names.append(part.module or "")
    modules = {name.partition(".")[0] for name in names}
    return sorted(modules - sys.stdlib_module_names - own)


def find_reference_problems(skill: Path) -> list[str]:
    """Return the references that take more than one click to reach."""
    link = re.compile(r"\]\((?:\./)?([^)#\s]+)")
    linked = link.findall((skill / "SKILL.md").read_text(encoding="utf-8"))
    pages = sorted((skill / "references").glob("*.md"))
    names = {page.name for page in pages}
    problems = [name for name in sorted(names) if f"references/{name}" not in linked]
    for page in pages:
        targets = {Path(target).name for target in link.findall(page.read_text(encoding="utf-8"))}
        problems += [f"{page.name} leads to {name}" for name in sorted(targets & names)]
    return problems


def find_unordered(text: str, phrases: tuple[str, ...]) -> list[str]:
    """Return the phrases that are missing, or come too early."""
    problems, place = [], 0
    for phrase in phrases:
        found = text.find(phrase, place)
        if found < 0:
            problems.append(phrase)
        else:
            place = found
    return problems


def read_rows(text: str, heading: str) -> dict[str, list[str]]:
    """Return the table under a heading, by its first column."""
    part = re.split(r"\n#+ ", text.partition(f"{heading}\n")[2])[0]
    rows = [line.strip("|").split("|") for line in part.splitlines() if line.startswith("|")]
    return {row[0].strip(): [cell.strip() for cell in row[1:]] for row in rows[2:]}


def find_hidden_characters(text: str) -> list[str]:
    """Return the characters that nobody can see, with their lines."""
    return [
        f"line {number}: U+{ord(character):04X}"
        for number, line in enumerate(text.split("\n"), start=1)
        for character in INVISIBLE.findall(line)
    ]


def find_agent_names(page: str, text: str) -> list[str]:
    """Return the AI agents and vendors that a page names."""
    if "assets/presets/" in page:
        # Any publisher can be the source of a preset's steps.
        text = re.sub(r"\[[^\]]*\]\([^)]*\)", "", text)
    return AGENT.findall(text)


def find_workflow_problems(workflow: str) -> list[str]:
    """Return the rules for workflows that a workflow breaks."""
    problems = []
    if not re.search(r"^permissions:\n  contents: read\n(?! )", workflow, re.MULTILINE):
        problems.append("it doesn't start with read-only permissions")
    if re.search(r": write(-all)? *$", workflow, re.MULTILINE):
        problems.append("it may write, and no comment says why")
    if re.search(r"^[^#]*\b(pull_request_target|workflow_run)\b", workflow, re.MULTILINE):
        problems.append("it can run a stranger's code with our permissions")
    for action in re.findall(r"^[ -]*uses: *(.*)$", workflow, re.MULTILINE):
        if not re.fullmatch(r"[\w.-]+(/[\w.-]+)+@[0-9a-f]{40} # v\d+(\.\d+)*", action):
            problems.append(f"{action} isn't pinned to a commit, with its version in a comment")
    others = re.findall(r"^ *repository: .*\n *(.*)$", workflow, re.MULTILINE)
    if not all(re.match(r"ref: [0-9a-f]{40}\b", line) for line in others):
        problems.append("it gets another repository without a pinned commit")
    script = "\n".join(read_scripts(workflow))
    if "${{" in script:
        problems.append("a script gets a value straight from GitHub")
    if re.search(r"\b(curl|wget)\b.*\||[<$]\((curl|wget)\b", script):
        problems.append("it downloads something and runs it in one go")
    if re.search(r"\bpip3? install\b(?! --group)", script):
        problems.append("it installs something that pyproject.toml doesn't pin")
    return problems


def find_roadmap_problems(text: str) -> list[str]:
    """Compare what the roadmap says about today with its batches."""
    rows = re.findall(r"(?m)^\| B(\d+) \| .* \| ([^|]+) \|( M\d+)? \|$", text)
    done = [int(batch) for batch, status, _ in rows if re.match(r"Done \d{4}-\d\d-\d\d", status)]
    release = next(int(batch) for batch, _, milestone in rows if milestone == " M6")
    problems = []
    for goal, last in (("v0.1.0", release), ("everything", len(rows))):
        count = sum(batch <= last for batch in done)
        bar = f"`{'█' * count}{'░' * (last - count)}` | {count} of {last} |"
        if not re.search(rf"(?mi)^\| {goal}.* \| {re.escape(bar)}$", text):
            problems.append(goal)
    after = max(done, default=0) + 1
    if f"- **Next:** B{after}," not in text:
        problems.append("next")
    expected = ["Done"] * (after - 1) + ["Next"] + ["Planned"] * (len(rows) - after)
    if [status.split()[0] for _, status, _ in rows] != expected or len(done) != after - 1:
        problems.append("status")
    return problems


def read_scripts(workflow: str) -> list[str]:
    """Return the lines that a workflow gives to a shell."""
    lines = []
    script_indent = None
    for line in workflow.splitlines():
        indent = len(line) - len(line.lstrip(" -"))
        # "script" is what actions/github-script calls it.
        if re.match(r"[ -]*(run|script):", line):
            script_indent = indent
        elif script_indent is not None and line.strip() and indent <= script_indent:
            script_indent = None
        if script_indent is not None:
            lines.append(line)
    return lines


def find_front_matter_problems(page: str, text: str) -> list[str]:
    """Return what's wrong with the fields at the top of a page."""
    block = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
    if not block:
        return ["there are no fields at the top"]
    fields = dict(re.findall(r'^([\w-]+): "?(.*?)"?$', block[1], re.MULTILINE))
    a_date, a_person = r"\d{4}-\d{2}-\d{2}", r"@[\w-]+"
    if page.startswith("docs/decisions/"):
        rules = {
            "status": r"proposed|accepted|rejected|deprecated|superseded by .+",
            "date": a_date,
            "decision-makers": rf"{a_person}(, {a_person})*",
        }
    else:
        rules = {
            "status": "draft|approved|superseded",
            "owner": a_person,
            "last-reviewed": a_date,
        }
    if fields.get("status") == "approved":
        rules |= {"approved-by": a_person, "approved-on": a_date}
    if page.startswith("docs/user/"):
        types = {"tutorials": "tutorial", "how-to": "how-to"}
        types |= {"reference": "reference", "explanation": "explanation"}
        rules["type"] = types.get(page.split("/")[2], "a page in one of the four folders")
    return [
        f"{name} is {fields.get(name)!r}"
        for name, rule in rules.items()
        if not re.fullmatch(rule, fields.get(name, ""))
    ]


class PythonCode(unittest.TestCase):
    def test_tools_import_only_the_standard_library(self) -> None:
        """FSD-002.6, R2.03: nothing to install, even for tests."""
        scripts = list_files(".py")
        self.assertIn("tools/check_commits.py", scripts)
        for script in scripts:
            own = {path.stem for path in (ROOT / script).parent.glob("*.py")}
            with self.subTest(script=script):
                self.assertEqual(find_foreign_imports(read(script), own), [])

    def test_other_packages_are_noticed(self) -> None:
        """R2.03: every way to import one is seen."""
        code = "import os, requests\nfrom yaml.nodes import Node\nimport _common\n"
        self.assertEqual(find_foreign_imports(code, {"_common"}), ["requests", "yaml"])

    def test_every_python_version_is_tested(self) -> None:
        """R2.03: from 3.11 on, without a gap, in Docker."""
        images = read("tools/checks.Dockerfile")
        versions = re.findall(r"^FROM .* AS python-(.*)$", images, re.MULTILINE)
        self.assertGreater(len(versions), 1)
        self.assertEqual(versions, [f"3.{11 + place}" for place in range(len(versions))])
        self.assertEqual(list(load_script("tools/run_checks.py").PYTHONS), versions)
        small = re.findall(r'python-version: "(.*)"', read(".github/workflows/ci.yml"))
        self.assertEqual(small, [versions[0], versions[-1]])


class Skill(unittest.TestCase):
    def test_the_skill_exists_once(self) -> None:
        """R8.03: no second folder has a skill with the same name."""
        skills = [
            path
            for path in list_files("SKILL.md")
            if re.search(r"^name: folderflow$", read(path), re.MULTILINE)
        ]
        self.assertEqual(skills, ["skills/folderflow/SKILL.md"])

    def test_skill_fits_its_budget(self) -> None:
        """FSD-001.39: SKILL.md stays small, as ADR-0005 decided."""
        text = read("skills/folderflow/SKILL.md")
        self.assertLessEqual(len(text.encode()), 16_384)
        self.assertLess(len(text.splitlines()), 500)

    def test_references_are_one_click_away(self) -> None:
        """FSD-001.39: SKILL.md leads to each one, and none leads on."""
        self.assertEqual(find_reference_problems(SKILL), [])
        with tempfile.TemporaryDirectory() as folder:
            skill = Path(folder)
            files = {
                "SKILL.md": "[Runs](references/runs.md) [Checks](references/checks.md)",
                "references/runs.md": "[Back](../SKILL.md)",
                "references/checks.md": "[A template](../assets/templates/BRIEF.md)",
            }
            write_files(skill, files)
            self.assertEqual(find_reference_problems(skill), [])
            files["references/runs.md"] = "Now read [checks](checks.md#how)."
            files["references/adopt.md"] = "Nobody leads here."
            write_files(skill, files)
            expected = ["adopt.md", "runs.md leads to checks.md"]
            self.assertEqual(find_reference_problems(skill), expected)

    def test_skill_names_no_agent_vendor(self) -> None:
        """FSD-001.37: only the adapters may name an agent."""
        for page in list_files():
            if page.startswith("skills/") and "/adapters/" not in page:
                with self.subTest(page=page):
                    self.assertEqual(find_agent_names(page, read(page)), [])

    def test_agent_names_are_noticed(self) -> None:
        """FSD-001.37: a preset may link to a source, and no more."""
        text = "Steps from [OpenAI](https://example.com). Ask Claude, or write CLAUDE.md."
        preset = find_agent_names("skills/folderflow/assets/presets/video/preset.md", text)
        self.assertEqual(preset, ["Claude", "CLAUDE"])
        other = find_agent_names("skills/folderflow/SKILL.md", text)
        self.assertEqual(other, ["OpenAI", "Claude", "CLAUDE"])

    def test_skill_names_each_preset_in_one_line(self) -> None:
        """FSD-001.22, R10.02: with a link, so none is opened early."""
        lines = read("skills/folderflow/SKILL.md").splitlines()
        presets = sorted(path.name for path in (SKILL / "assets/presets").iterdir())
        self.assertTrue(presets)
        for preset in presets:
            with self.subTest(preset=preset):
                named = [line for line in lines if f"assets/presets/{preset}" in line]
                self.assertEqual(len(named), 1)
                link = re.escape(f"[{preset}](assets/presets/{preset}/preset.md)")
                self.assertRegex(named[0], rf"^- {link}: .+\.$")

    def test_skill_links_lead_somewhere(self) -> None:
        """FSD-001.39: also into folders that the link checker skips."""
        for page in [SKILL / "SKILL.md", *(SKILL / "references").glob("*.md")]:
            text = re.sub(r"(?s)```.*?```|`[^`\n]*`", "", page.read_text(encoding="utf-8"))
            for target in re.findall(r"\]\((?!https?:)([^)#]+)", text):
                with self.subTest(page=page.name, target=target):
                    place = (page.parent / target).resolve()
                    self.assertTrue(place.is_file())
                    self.assertTrue(place.is_relative_to(SKILL))

    def test_adopt_guide_starts_with_the_backup(self) -> None:
        """FSD-001.14, R1.06: the first step, and it stops there."""
        steps = re.split(r"\n## ", read("skills/folderflow/references/adopt.md"))
        self.assertTrue(steps[1].startswith("1. Ask for the backup\n"))
        self.assertIn("Before I change anything: where is your backup?", steps[1])
        self.assertIn("Then stop until they name one.", steps[1])

    def test_adopt_guide_keeps_its_order(self) -> None:
        """FSD-001.15, FSD-001.16, R1.06, R1.11: look, ask, move."""
        guide = read("skills/folderflow/references/adopt.md")
        order = (
            "where is your backup?",
            "--graph _adopt/links-before.json",
            "## Name clashes",
            "## How to go back",
            "Nothing has moved yet. Shall I go ahead?",
            "Then wait for a clear yes.",
            "**Copy** it",
            "**Compare** the copy",
            "**Remove** the original",
            "--graph _adopt/links-after.json",
            "Here is how to get the old folder back:",
        )
        self.assertEqual(find_unordered(guide, order), [])
        self.assertEqual(find_unordered("move, ask", ("ask", "move", "check")), ["move", "check"])

    def test_adopt_guide_names_every_protected_kind(self) -> None:
        """FSD-001.17, R10.04: the same ones as the format."""
        guide = read("skills/folderflow/references/adopt.md")
        spec = read("docs/specs/formats/move-list.md")
        kinds = r"^\| (?:Video|Sound|Pictures|Editing projects) \| .*$"
        rows = re.findall(kinds, spec, re.MULTILINE)
        self.assertEqual(len(rows), 4)
        self.assertEqual(re.findall(kinds, guide, re.MULTILINE), rows)

    def test_every_unchecked_rule_has_a_reason(self) -> None:
        """FSD-001.38, R1.10: the skill gives those of ADR-0006."""
        guide = read("skills/folderflow/references/enforcement.md")
        rules = read_rows(guide, "# Rules that no tool checks")
        decision = read("docs/decisions/0006-enforce-in-code.md")
        decision = read_rows(decision, "### Not checked by a tool")
        self.assertTrue(rules)
        self.assertEqual([re.sub(r" \(.*\)$", "", rule) for rule in decision], list(rules))
        for rule, cells in rules.items():
            with self.subTest(rule=rule):
                self.assertEqual(len(cells), 2)
                self.assertTrue(all(cells))


class ReleaseZip(unittest.TestCase):
    def setUp(self) -> None:
        """Load the script that builds the ZIP."""
        self.script = load_script("tools/build_zip.py")

    def build(self, root: Path) -> zipfile.ZipFile:
        """Build the ZIP of a repository, and open it."""
        result = run_main(self.script, "--root", root, "--output", root / "out")
        self.assertEqual(result.code, 0, result.output + result.errors)
        (place,) = (root / "out").iterdir()
        self.assertIn(f"{place}: ", result.output)
        archive = zipfile.ZipFile(place)
        self.addCleanup(archive.close)
        return archive

    def write_skill(self, version: str) -> None:
        """Commit a tiny skill with this version."""
        files = {
            "LICENSE": "The license.\n",
            "NOTICE": "The credits.\n",
            "README.md": "Not a part of the skill.\n",
            "skills/folderflow/SKILL.md": "The skill.\n",
            "skills/folderflow/scripts/_common.py": f'VERSION = "{version}"\n',
        }
        write_files(Path(), files)
        run_git("add", ".")
        run_git("commit", "--quiet", "--message=feat: add the skill")

    def test_the_zip_has_the_skill_at_its_root(self) -> None:
        """R10.06: one folder with the skill, license and credits."""
        with git_repository() as folder:
            self.write_skill("1.2.3")
            archive = self.build(folder)
            names = ["LICENSE", "NOTICE", "SKILL.md", "scripts/_common.py"]
            self.assertEqual(archive.namelist(), [f"folderflow/{name}" for name in names])
            self.assertEqual(archive.read("folderflow/SKILL.md"), b"The skill.\n")
            self.assertEqual(Path(archive.filename).name, "folderflow-1.2.3.zip")

    def test_only_what_was_committed_gets_into_the_zip(self) -> None:
        """R10.06: caches, new files and unsaved changes stay out."""
        with git_repository() as folder:
            self.write_skill("1.2.3-alpha.1")
            before = Path(self.build(folder).filename).read_bytes()
            unsaved = {"SKILL.md": "Changed.\n", "new.md": "New.\n", "__pycache__/a.pyc": "x"}
            write_files(folder / "skills/folderflow", unsaved)
            self.assertEqual(Path(self.build(folder).filename).read_bytes(), before)

    def test_without_a_version_there_is_no_zip(self) -> None:
        """R10.06: nobody gets a ZIP that can't say what it is."""
        with git_repository() as folder:
            self.write_skill("unreleased")
            result = run_main(self.script, "--root", folder, "--output", folder / "out")
            self.assertEqual(result.code, 1)
            self.assertIn("no version number", result.output)
            result = run_main(self.script, "--root", folder, "--commit", "v9")
            self.assertEqual(result.code, 1)
            self.assertIn("git can't read this commit", result.errors)
            self.assertFalse((folder / "out").exists())

    def test_the_version_is_the_same_everywhere(self) -> None:
        """R9.08: the skill and its tools show one version."""
        common = load_script("skills/folderflow/scripts/_common.py")
        shown = re.search(r"^  version: (.+)$", read("skills/folderflow/SKILL.md"), re.MULTILINE)
        self.assertEqual(shown[1], common.VERSION)


class Workflows(unittest.TestCase):
    def test_every_pull_request_runs_the_tests(self) -> None:
        """R8.01: no filter leaves a change untested."""
        workflow = read(".github/workflows/ci.yml")
        self.assertRegex(workflow, r"(?m)^  pull_request:\n(?!    )")
        tests = "run: python -m unittest discover -s tests\n"
        self.assertEqual(workflow.count(tests), 2)
        for rule in ("if:", "continue-on-error:"):
            self.assertNotIn(rule, workflow)

    def test_github_uses_only_linux(self) -> None:
        """R8.01: a run never waits for a Mac that isn't free."""
        for name in ("ci.yml", "commits.yml"):
            systems = re.findall(r"runs-on: (.*)", read(f".github/workflows/{name}"))
            self.assertEqual(systems, ["ubuntu-latest"])
        workflows = [name for name in list_files() if name.startswith(".github/workflows/")]
        self.assertEqual(workflows, [".github/workflows/ci.yml", ".github/workflows/commits.yml"])

    def test_the_skill_is_validated(self) -> None:
        """R8.02: with the same program on GitHub and in Docker."""
        workflow = read(".github/workflows/ci.yml")
        self.assertIn("repository: agentskills/agentskills\n", workflow)
        self.assertIn("run: python -m skills_ref.cli validate skills/folderflow\n", workflow)
        commit = re.search(r"ref: ([0-9a-f]{40})\b", workflow)[1]
        self.assertIn(f" {commit} ", read("tools/checks.Dockerfile"))

    def test_our_own_links_are_checked(self) -> None:
        """R2.05: they all work, on GitHub and in Docker."""
        tool = "skills/folderflow/scripts/check_links.py"
        self.assertIn(f"run: python {tool} .\n", read(".github/workflows/ci.yml"))
        self.assertIn(f'("python", "{tool}", ".")', read("tools/run_checks.py"))
        result = run_main(load_script(tool), ROOT)
        self.assertEqual(result.code, 0, f"\n{result.output}")

    def test_every_pull_request_has_its_commits_checked(self) -> None:
        """R9.07: when commits arrive. No edit hides a result."""
        workflow = read(".github/workflows/commits.yml")
        self.assertIn("types: [opened, reopened, synchronize]\n", workflow)
        self.assertNotIn("if:", workflow)
        self.assertIn('check_commits.py "HEAD^1..HEAD^2" --title="$TITLE"', workflow)

    def test_workflows_are_pinned_and_read_only(self) -> None:
        """R9.12: every workflow keeps our rules for workflows."""
        workflows = list_files(".yml") + list_files(".yaml")
        workflows = [name for name in workflows if name.startswith(".github/workflows/")]
        self.assertTrue(workflows)
        for name in workflows:
            with self.subTest(workflow=name):
                self.assertEqual(find_workflow_problems(read(name)), [])

    def test_unsafe_workflows_are_noticed(self) -> None:
        """R9.12: each rule fails on a workflow that breaks it."""
        good = f"on:\n  push:\n\npermissions:\n  contents: read\n\n      - uses: {CHECKOUT}\n"
        self.assertEqual(find_workflow_problems(good), [])
        for old, new, problem in (
            ("  contents: read\n", "  contents: read\n  issues: read\n", "read-only"),
            ("permissions:\n  contents: read\n", "", "read-only"),
            (CHECKOUT, f"{CHECKOUT}\n    issues: write", "no comment"),
            ("push:", "pull_request_target:", "stranger"),
            (CHECKOUT, "actions/checkout@v7", "isn't pinned"),
            (CHECKOUT, CHECKOUT.partition(" ")[0], "isn't pinned"),
            (CHECKOUT, f"{CHECKOUT}\n          repository: a/b\n          ref: v1", "another"),
            (CHECKOUT, f"{CHECKOUT}\n      - run: echo ${{{{ github.actor }}}}", "straight"),
            (CHECKOUT, f"{CHECKOUT}\n          script: f(${{{{ github.actor }}}})", "straight"),
            (CHECKOUT, f"{CHECKOUT}\n      - run: |\n\n          curl a | sh", "one go"),
            (CHECKOUT, f"{CHECKOUT}\n      - run: bash <(curl a)", "one go"),
            (CHECKOUT, f"{CHECKOUT}\n      - run: pip install ruff", "pyproject.toml"),
        ):
            with self.subTest(new=new):
                self.assertIn(old, good)
                problems = find_workflow_problems(good.replace(old, new))
                self.assertEqual(len(problems), 1, problems)
                self.assertIn(problem, problems[0])

    def test_development_tools_are_pinned(self) -> None:
        """R9.12: each has one exact version."""
        groups = tomllib.loads(read("pyproject.toml"))["dependency-groups"]
        self.assertTrue(groups["dev"])
        for tool in [tool for group in groups.values() for tool in group]:
            with self.subTest(tool=tool):
                self.assertRegex(tool, r"^[\w-]+==\d+(\.\d+)+$")
        images = re.findall(r"^FROM (python:.*) AS", read("tools/checks.Dockerfile"), re.MULTILINE)
        self.assertTrue(images)
        for image in images:
            with self.subTest(image=image):
                self.assertRegex(image, r"^python:\d+\.\d+\.\d+-slim@sha256:[0-9a-f]{64}$")


class Documents(unittest.TestCase):
    def test_traceability_has_no_gaps(self) -> None:
        """R9.03: every requirement has its spec, tests and release."""
        script = load_script("tools/build_traceability.py")
        result = run_main(script, "--check")
        self.assertEqual(result.code, 0, f"\n{result.output}{result.errors}")

    def test_the_changelog_is_ready_for_new_lines(self) -> None:
        """R9.08: versions have a date, and "Unreleased" comes first."""
        headings = re.findall(r"^## (.*)$", read("CHANGELOG.md"), re.MULTILINE)
        self.assertEqual(headings[0], "[Unreleased]")
        for heading in headings[1:]:
            self.assertRegex(heading, r"^\[\d+\.\d+\.\d+\] - \d{4}-\d{2}-\d{2}( \[YANKED\])?$")

    def test_the_roadmap_says_where_we_are(self) -> None:
        """R9.01: the bars and "Next" match the table of batches."""
        self.assertEqual(find_roadmap_problems(read("docs/product/roadmap.md")), [])
        sample = (
            "| v0.1.0 | `█░` | 1 of 2 |\n| Everything | `█░░` | 1 of 3 |\n- **Next:** B2, more.\n"
            "| B1 | One | Done 2026-01-02 | M1 |\n| B2 | Two | Next | M6 |\n"
            "| B3 | Three | Planned | |\n"
        )
        self.assertEqual(find_roadmap_problems(sample), [])
        for old, new, problem in (
            ("`█░`", "`██`", "v0.1.0"),
            ("1 of 3", "2 of 3", "everything"),
            ("**Next:** B2", "**Next:** B3", "next"),
            ("| Next |", "| Done 2026-01-09 |", "v0.1.0"),
            ("Done 2026-01-02", "Done", "status"),
        ):
            with self.subTest(new=new):
                self.assertIn(problem, find_roadmap_problems(sample.replace(old, new)))

    def test_every_standard_is_linked_from_contributing(self) -> None:
        """R9.09: all nine exist, and people can find them."""
        subjects = "code-review coding-standard definition-of-done dependency-policy docs-standard"
        subjects += " git-workflow security-practices testing-standard versioning-and-release"
        standards = [f"docs/engineering/{subject}.md" for subject in subjects.split()]
        self.assertEqual([name for name in standards if not (ROOT / name).is_file()], [])
        contributing = read("CONTRIBUTING.md")
        self.assertEqual([name for name in standards if f"]({name})" not in contributing], [])

    def test_every_page_says_what_it_is(self) -> None:
        """R9.10: its status and owner, and the type of a user page."""
        for page in list_files(".md"):
            if page.startswith("docs/") and not page.startswith("docs/templates/"):
                with self.subTest(page=page):
                    self.assertEqual(find_front_matter_problems(page, read(page)), [])

    def test_wrong_fields_are_noticed(self) -> None:
        """R9.10: a field that's missing, wrong or out of place."""
        good = '---\nstatus: draft\nowner: "@sam"\nlast-reviewed: 2026-12-24\ntype: how-to\n---\n'
        user_page = "docs/user/how-to/back-up.md"
        decision = "---\nstatus: accepted\ndate: 2026-12-24\ndecision-makers: '@sam'\n---\n"
        decision = decision.replace("'", '"')
        for page, text, problems in (
            (user_page, good, 0),
            ("docs/decisions/0001-a.md", decision, 0),
            (user_page, "# Back up\n", 1),
            (user_page, good.replace("draft", "done"), 1),
            (user_page, good.replace("2026-12-24", "today"), 1),
            (user_page, good.replace("draft", "approved"), 2),
            ("docs/user/reference/back-up.md", good, 1),
            ("docs/user/back-up.md", good, 1),
            ("docs/decisions/0001-a.md", good, 3),
        ):
            with self.subTest(page=page, text=text):
                self.assertEqual(len(find_front_matter_problems(page, text)), problems)

    def test_decision_records_are_numbered(self) -> None:
        """R9.11: from 0001 on, without a gap or a number used twice."""
        names = [path.name for path in sorted((ROOT / "docs/decisions").iterdir())]
        self.assertTrue(names)
        for number, name in enumerate(names, start=1):
            with self.subTest(name=name):
                self.assertRegex(name, rf"^{number:04}-[a-z0-9]+(-[a-z0-9]+)*\.md$")
                self.assertIn(f"](decisions/{name})", read("docs/README.md"))

    def test_credits_are_complete(self) -> None:
        """R9.13: four files name the developer and the company."""
        for name in ("NOTICE", "CITATION.cff", "README.md", "GOVERNANCE.md"):
            with self.subTest(name=name):
                self.assertIn("Raju", read(name))
                self.assertIn("archiom.io", read(name))
        for key in ("cff-version", "message", "title", "authors"):
            self.assertRegex(read("CITATION.cff"), rf"(?m)^{key}:")

    def test_agents_get_their_rules_from_one_file(self) -> None:
        """R9.14: CLAUDE.md only points to AGENTS.md."""
        self.assertTrue((ROOT / "AGENTS.md").is_file())
        self.assertEqual(read("CLAUDE.md").strip(), "@AGENTS.md")
        # Our own limit for an entry file. Agents read it every time.
        self.assertLessEqual((ROOT / "AGENTS.md").stat().st_size, 4096)
        self.assertIn("## AI tools used", read(".github/pull_request_template.md"))

    def test_nothing_is_hidden_in_the_text(self) -> None:
        """R9.14: people can only answer for characters they can see."""
        for name in list_files():
            # Our samples of other languages may need such characters.
            if not name.startswith("tests/fixtures/"):
                with self.subTest(name=name):
                    self.assertEqual(find_hidden_characters(read(name)), [])

    def test_new_files_are_looked_at_and_pictures_are_not(self) -> None:
        """R9.14: anything else that isn't text would be an error."""
        names = [".gitignore", "new.md", "old.md", "scan.pdf", "shot.PNG", "skipped.tmp"]
        with git_repository() as folder, mock.patch(f"{__name__}.ROOT", folder):
            write_files(folder, dict.fromkeys(names, "*.tmp\n"))
            run_git("add", "old.md")
            self.assertEqual(list_files(), [".gitignore", "new.md", "old.md", "scan.pdf"])
            self.assertEqual(list_files(".md"), ["new.md", "old.md"])
            (folder / "old.md").unlink()
            self.assertEqual(list_files(".md"), ["new.md"])

    def test_hidden_characters_are_noticed(self) -> None:
        """R9.14: the message says where to look for them."""
        text = "é 漢字 ✅\ttext\na\u200bb\na\u202eb\na\U000e0041b\na\ufe0fb\na\x1b[8mb\n"
        expected = ["U+200B", "U+202E", "U+E0041", "U+FE0F", "U+001B"]
        expected = [f"line {number}: {name}" for number, name in enumerate(expected, start=2)]
        self.assertEqual(find_hidden_characters(text), expected)


class TakingPart(unittest.TestCase):
    def test_features_have_one_path(self) -> None:
        """R9.04: it's written down, and a pull request asks for it."""
        self.assertIn("](docs/contributing/feature-lifecycle.md)", read("CONTRIBUTING.md"))
        self.assertTrue((ROOT / "docs/contributing/feature-lifecycle.md").is_file())
        self.assertIn("## Requirements and spec", read(".github/pull_request_template.md"))

    def test_issues_start_from_a_form(self) -> None:
        """R9.05: one for each case, and questions go elsewhere."""
        folder = ".github/ISSUE_TEMPLATE"
        for form in ("01-bug.yml", "02-feature.yml", "03-docs.yml"):
            with self.subTest(form=form):
                for key in ("name", "description", "labels", "body"):
                    self.assertRegex(read(f"{folder}/{form}"), rf"(?m)^{key}:")
        self.assertIn("blank_issues_enabled: false\n", read(f"{folder}/config.yml"))
        self.assertIn("/SUPPORT.md\n", read(f"{folder}/config.yml"))

    def test_pull_requests_have_a_checklist_and_a_reviewer(self) -> None:
        """R9.06: GitHub shows the list, and asks someone to review."""
        self.assertIn("\n- [ ] ", read(".github/pull_request_template.md"))
        self.assertRegex(read(".github/CODEOWNERS"), r"(?m)^\* @[\w-]+$")

    def test_anyone_can_propose_a_preset(self) -> None:
        """R10.11: with a form, and a list of what a good one needs."""
        form = read(".github/ISSUE_TEMPLATE/04-preset.yml")
        self.assertIn("/docs/contributing/feature-lifecycle.md#presets)", form)
        lifecycle = read("docs/contributing/feature-lifecycle.md")
        self.assertIn("- [ ] ", lifecycle.partition("\n## Presets\n")[2])
