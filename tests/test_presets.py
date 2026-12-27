"""Tests for the presets: their format, and the workspaces they make.

Each preset is set up the way an agent would do it, in a folder of its
own. The answers are made up.
"""

import contextlib
import re
import shutil
import tempfile
import unittest
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from helpers import ROOT, list_names, load_script, run_main, write_files

ASSETS = ROOT / "skills/folderflow/assets"
PRESETS = ASSETS / "presets"
LAYOUTS = {"video": "flow", "client-outreach": "registry", "research": "sourcebook"}
TOOLS = {
    path.stem: load_script(f"skills/folderflow/scripts/{path.name}")
    for path in (ROOT / "skills/folderflow/scripts").glob("[!_]*.py")
}
CODE = re.compile(r"`([^`]+)`")
LISTING = re.compile(
    r"make the listing `(\w+)/_listing\.md` with the fields? (.+?), sorted by (\S+)\."
)
PRESET_BUDGET = 32_768
FILE_BUDGET = 4_096

FIELDS = ("preset", "layout", "for", "reviewed-by", "reviewed-on", "tried-by", "personal-data")
PARTS = ("Sources", "Check first", "Ask", "Sets up", "Protected files", "Limits")
WEB_LINK = re.compile(r"\]\(https://[^)\s]+\)")
A_DATE = r"\d{4}-\d{2}-\d{2}"


def read(path: Path) -> str:
    """Return the text of a file."""
    return path.read_text(encoding="utf-8")


def read_header(text: str) -> dict[str, str]:
    """Return the fields at the top of a file."""
    block = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
    return dict(re.findall(r"^([\w-]+): (.+)$", block[1], re.MULTILINE)) if block else {}


def read_parts(text: str) -> dict[str, str]:
    """Return what stands under each second-level heading."""
    pieces = re.split(r"^## (.+)\n", text, flags=re.MULTILINE)
    return dict(zip(pieces[1::2], pieces[2::2], strict=True))


def list_items(text: str) -> list[str]:
    """Return the items of the lists in a text, without their marks."""
    return re.findall(r"^(?:-|\d+\.) (.+)$", text, re.MULTILINE)


def measure(folder: Path) -> int:
    """Return how many bytes all files in a folder take."""
    return sum(path.stat().st_size for path in folder.rglob("*") if path.is_file())


def set_up(preset: Path, workspace: Path) -> None:
    """Make a workspace from a preset, as the skill describes it."""
    shutil.copytree(preset, workspace, ignore=shutil.ignore_patterns("preset.md"))
    (workspace / "entry.md").rename(workspace / "AGENTS.md")
    for item in list_items(read_parts(read(preset / "preset.md"))["Sets up"]):
        if folder := re.match(r"`([\w-]+/)`", item):
            (workspace / folder[1]).mkdir(exist_ok=True)
    fill_gaps(workspace)


def fill_gaps(workspace: Path) -> None:
    """Answer every open question with something made up."""
    for page in workspace.rglob("*.md"):
        text = re.sub(r"(?m)^((?:- )?)Fill in:.*$", r"\1Assumed: a made-up answer.", read(page))
        page.write_text(text, encoding="utf-8", newline="\n")


@contextmanager
def workspace_from(name: str) -> Iterator[Path]:
    """Work with a preset that was set up in a temporary folder."""
    with tempfile.TemporaryDirectory() as folder:
        workspace = Path(folder) / name
        set_up(PRESETS / name, workspace)
        yield workspace


def find_format_problems(preset: Path) -> list[str]:
    """Make a workspace from a preset, the way the skill says."""
    text = read(preset / "preset.md")
    header, parts = read_header(text), read_parts(text)
    problems = []
    if tuple(header) != FIELDS:
        problems.append("fields")
    if header.get("preset") != preset.name:
        problems.append("name")
    if header.get("layout") not in LAYOUTS.values():
        problems.append("layout")
    review = (header.get("reviewed-by"), header.get("reviewed-on", ""))
    waiting = review == ("nobody yet", "not yet")
    if not waiting and ("nobody yet" in review or not re.fullmatch(A_DATE, review[1])):
        problems.append("review")
    if header.get("personal-data") not in ("yes", "no"):
        problems.append("personal data")
    if tuple(parts) != PARTS:
        problems.append("parts")
    if not all(part.strip() for part in parts.values()):
        problems.append("empty part")
    if not WEB_LINK.search(parts.get("Sources", "")):
        problems.append("source")
    rules = parts.get("Check first", "")
    if rules.strip() != "None." and not WEB_LINK.search(rules):
        problems.append("outside rules")
    if not 1 <= len(list_items(parts.get("Ask", ""))) <= 7:
        problems.append("questions")
    if list_names(preset) != ["entry.md", "flow", "kit", "preset.md"]:
        problems.append("files")
    return problems


def find_workspace_problems(workspace: Path) -> list[str]:
    """Return the rules of FSD-006 that a new workspace breaks.

    This stands in for check.py until that tool exists.
    """
    entry = workspace / "AGENTS.md"
    problems = []
    if not {"Where to go", "Next time"} <= read_parts(read(entry)).keys():
        problems.append("the entry file lacks a part")
    stages = sorted((workspace / "flow").iterdir())
    if len({stage.name[:2] for stage in stages}) < len(stages):
        problems.append("two stages have the same number")
    briefs = [stage / "BRIEF.md" for stage in stages]
    problems += [
        f"{page.parent.name}/{page.name} is too big"
        for page in [entry, *briefs]
        if page.stat().st_size > FILE_BUDGET
    ]
    for brief in briefs:
        problems += [f"{brief.parent.name}: {problem}" for problem in find_brief_problems(brief)]
    for page in sorted(workspace.rglob("*.md")):
        if "templates" not in page.parts and re.search(r"(?m)^(- )?Fill in:", read(page)):
            problems.append(f"{page.name} has an open gap")
    return problems


def find_brief_problems(brief: Path) -> list[str]:
    """Return the rules of docs/specs/formats/brief.md it breaks."""
    parts = read_parts(read(brief))
    names = [name for name in parts if name != "Write scope"]
    if names != ["Reads", "Does", "Writes", "Gate"] or not all(map(list_items, parts.values())):
        return ["a part is missing"]
    problems = []
    for line in list_items(parts["Reads"]) + list_items(parts["Writes"]):
        if not re.search(r"\]\([^)]+\)|`[^`]*/[^`]*`", line):
            problems.append(f"no file is named in: {line}")
    scope = re.findall(r"\]\(([^)]+)\)", parts.get("Write scope", ""))
    if any(re.fullmatch(r"(\.\./)*(\.\.|runs|flow)?/?", place) for place in scope):
        problems.append("the write scope is too wide")
    for line in list_items(parts["Writes"]):
        own = line.startswith(f"`{brief.parent.name}/")
        if not own and not any(f"]({place})" in line for place in scope):
            problems.append(f"outside the write scope: {line}")
    checker, *conditions = list_items(parts["Gate"])
    if not re.fullmatch(r"Checker: (person|script|model)", checker) or not conditions:
        problems.append("the gate isn't complete")
    return problems


class Presets(unittest.TestCase):
    def test_the_presets_of_this_release_exist(self) -> None:
        """FSD-001.21, R10.01: three, one for each layout."""
        self.assertEqual(list_names(PRESETS), sorted(LAYOUTS))
        for name, layout in LAYOUTS.items():
            with self.subTest(preset=name):
                self.assertEqual(read_header(read(PRESETS / name / "preset.md"))["layout"], layout)

    def test_presets_follow_their_format(self) -> None:
        """FSD-001.23, R10.03, R10.13: every field and part is there."""
        for name in LAYOUTS:
            with self.subTest(preset=name):
                self.assertEqual(find_format_problems(PRESETS / name), [])

    def test_a_preset_in_another_format_is_noticed(self) -> None:
        """FSD-001.23, R10.03, R10.13: each rule fails on a sample."""
        for old, new, problem in (
            ("tried-by: nobody yet\n", "", "fields"),
            ("preset: video", "preset: films", "name"),
            ("layout: flow", "layout: list", "layout"),
            ("reviewed-on: 2026-12-26", "reviewed-on: not yet", "review"),
            ("reviewed-by: Raju H", "reviewed-by: nobody yet", "review"),
            ("personal-data: no", "personal-data: maybe", "personal data"),
            ("## Limits", "## Limit", "parts"),
            ("## Limits\n", "## Limits\n<!--", "empty part"),
            ("](https://vimeo.com", "](http://vimeo.com", "source"),
            ("](https://support", "](support", "outside rules"),
            ("5. Do you", "5. A?\n6. B?\n7. C?\n8. Do you", "questions"),
        ):
            with self.subTest(new=new), tempfile.TemporaryDirectory() as folder:
                preset = Path(folder) / "video"
                shutil.copytree(PRESETS / "video", preset)
                text = read(preset / "preset.md")
                self.assertIn(old, text)
                text = text.replace(old, new).partition("<!--")[0]
                write_files(preset, {"preset.md": text})
                self.assertEqual(find_format_problems(preset), [problem])
                write_files(preset, {"notes.md": "Not part of a preset."})
                self.assertEqual(find_format_problems(preset), [problem, "files"])

    def test_a_preset_may_wait_for_its_review(self) -> None:
        """FSD-001.23, R10.03: both fields say so."""
        with tempfile.TemporaryDirectory() as folder:
            preset = Path(folder) / "video"
            shutil.copytree(PRESETS / "video", preset)
            text = read(preset / "preset.md")
            text = re.sub("(?m)^reviewed-by: .*$", "reviewed-by: nobody yet", text)
            text = re.sub("(?m)^reviewed-on: .*$", "reviewed-on: not yet", text)
            write_files(preset, {"preset.md": text})
            self.assertEqual(find_format_problems(preset), [])

    def test_presets_fit_their_budget(self) -> None:
        """FSD-001.23, R10.02: all files of one, taken together."""
        for name in LAYOUTS:
            with self.subTest(preset=name):
                self.assertLessEqual(measure(PRESETS / name), PRESET_BUDGET)
        with tempfile.TemporaryDirectory() as folder:
            half = "a" * (PRESET_BUDGET // 2)
            write_files(Path(folder), {"entry.md": half, "kit/voice.md": half + "a"})
            self.assertGreater(measure(Path(folder)), PRESET_BUDGET)

    def test_personal_data_is_mentioned_in_the_entry_file(self) -> None:
        """FSD-001.28, R10.08: exactly when the preset holds some."""
        for name in LAYOUTS:
            with self.subTest(preset=name):
                header = read_header(read(PRESETS / name / "preset.md"))
                part = read_parts(read(PRESETS / name / "entry.md")).get("Private data", "")
                self.assertEqual("public repository" in part, header["personal-data"] == "yes")

    def test_protected_kinds_reach_the_entry_file(self) -> None:
        """FSD-001.29, R10.04: whatever a preset adds stays put."""
        added = {}
        for name in LAYOUTS:
            parts = read_parts(read(PRESETS / name / "preset.md"))
            entry = read_parts(read(PRESETS / name / "entry.md")).get("Protected files", "")
            added[name] = re.findall(r"(?m)^- (`[^`]+`)", parts["Protected files"])
            for kind in added[name]:
                with self.subTest(preset=name, kind=kind):
                    self.assertIn(f"- {kind}", entry)
        self.assertEqual(added["research"], ["`data/`", "`texts/`", "`.pdf`"])
        video = read_parts(read(PRESETS / "video/entry.md"))["Protected files"]
        self.assertIn("- `media/`", video)


class Workspaces(unittest.TestCase):
    def test_workspaces_from_presets_pass_every_tool(self) -> None:
        """FSD-001.6, FSD-001.24, R10.01: set up, then checked."""
        # A new tool belongs in this test too.
        extra = {"check_links": [], "new_run": ["2027-01-first-run"]}
        known = ["build_listing", "check", "check_links", "new_run", "status", "verify_quotes"]
        self.assertEqual(sorted(TOOLS), known)
        for name in LAYOUTS:
            with self.subTest(preset=name), workspace_from(name) as workspace:
                self.assertNotIn("preset.md", list_names(workspace))
                for tool, script in TOOLS.items():
                    result = run_main(script, workspace, *extra.get(tool, ["--allow-empty"]))
                    self.assertEqual(result.code, 0, f"\n{tool}: {result.output}")
                self.assertEqual(find_workspace_problems(workspace), [])

    def test_notes_from_the_templates_pass_every_tool(self) -> None:
        """FSD-001.24, R10.01: with the listings it asks for."""
        made = []
        for name in LAYOUTS:
            asked = LISTING.findall(read(PRESETS / name / "preset.md"))
            with self.subTest(preset=name), workspace_from(name) as workspace:
                write_files(workspace, {"texts/(file).txt": "1\n2\n(The exact words)\n4\n"})
                for folder, fields, order in asked:
                    template = f"kit/templates/{folder.removesuffix('s')}.md"
                    write_files(workspace, {f"{folder}/a-note.md": read(workspace / template)})
                    flags = ["--collection", folder, "--fields", ",".join(CODE.findall(fields))]
                    flags += [] if order == "name" else ["--sort", order.strip("`")]
                    result = run_main(TOOLS["build_listing"], workspace, *flags)
                    self.assertEqual(result.code, 0, f"\n{result.output}")
                    made.append(f"{folder}/_listing.md")
                    self.assertIn("](a-note.md)", read(workspace / made[-1]))
                if name == "research":
                    result = run_main(TOOLS["verify_quotes"], workspace)
                    self.assertIn("0 findings. Checked 1 quote", result.output)
        self.assertEqual(
            made, ["clients/_listing.md", "sources/_listing.md", "findings/_listing.md"]
        )

    def test_every_command_in_the_skill_works_as_written(self) -> None:
        """FSD-001.24: An agent copies a command, and it runs."""
        commands = [
            (page.name, line.split())
            for page in sorted((ROOT / "skills/folderflow").rglob("*.md"))
            for line in read(page).splitlines()
            if line.strip().startswith("python3 scripts/")
        ]
        self.assertGreater(len(commands), 10)
        for page, (_, script, _, *rest) in commands:
            with (
                self.subTest(page=page, script=script, rest=rest),
                workspace_from("client-outreach") as workspace,
                contextlib.chdir(workspace.parent),
            ):
                (workspace / "_adopt").mkdir()
                # The folder's name alone, as most people type it.
                result = run_main(TOOLS[Path(script).stem], workspace.name, *rest)
                self.assertIn(result.code, (0, 1), result.errors)

    def test_the_entry_file_says_how_a_run_is_kept(self) -> None:
        """FSD-001.24, R10.01: an agent without the skill can go on."""
        entries = [PRESETS / name / "entry.md" for name in LAYOUTS]
        for entry in [ASSETS / "templates/AGENTS.md", *entries]:
            with self.subTest(entry=entry.parent.name):
                always = read_parts(read(entry))["Always"]
                for words in ("`runs/`", "`inputs/`", "`verdict.md`", "`pass`", "`fail: `"):
                    self.assertIn(words, always)

    def test_the_entry_file_leads_to_everything(self) -> None:
        """FSD-001.24: every folder it has is behind one link."""
        for name in LAYOUTS:
            with self.subTest(preset=name), workspace_from(name) as workspace:
                parts = read_parts(read(workspace / "AGENTS.md"))
                places = parts["Where to go"] + parts.get("Protected files", "")
                for folder in [path.name for path in workspace.iterdir() if path.is_dir()]:
                    self.assertRegex(places, rf"[(`]{folder}/[)`]")
        self.assertIn("](flow/)", read(ASSETS / "templates/AGENTS.md"))

    def test_a_workspace_that_breaks_a_rule_is_noticed(self) -> None:
        """FSD-001.6, R1.01, R1.03: each rule fails on a sample."""
        brief = "flow/01-find/BRIEF.md"
        for page, old, new, problem in (
            ("AGENTS.md", "## Next time", "## Later", "lacks a part"),
            ("AGENTS.md", "# Client outreach", "# " + "a" * FILE_BUDGET, "too big"),
            ("kit/offer.md", "Assumed:", "Fill in:", "open gap"),
            (brief, "## Does", "## How", "a part is missing"),
            (brief, "- `inputs/`: any", "- Any", "no file is named"),
            (brief, "- [Clients](../../clients/)\n", "- [All](../../)\n", "too wide"),
            (brief, "- `01-find/this", "- `02-qualify/this", "outside the write scope"),
            (brief, "- Checker: person\n", "", "the gate isn't complete"),
        ):
            with self.subTest(new=new[:40]), workspace_from("client-outreach") as workspace:
                text = read(workspace / page)
                self.assertIn(old, text)
                write_files(workspace, {page: text.replace(old, new)})
                self.assertIn(problem, "\n".join(find_workspace_problems(workspace)))
        with workspace_from("video") as workspace:
            (workspace / "flow/02-script").rename(workspace / "flow/01-script")
            self.assertIn("two stages have the same number", find_workspace_problems(workspace))

    def test_the_templates_make_a_workspace_that_works(self) -> None:
        """FSD-001.6, R1.01: with every gap filled in."""
        templates = ASSETS / "templates"
        expected = ["AGENTS.md", "BRIEF.md", "note.md", "run.md", "source-note.md", "verdict.md"]
        self.assertEqual(list_names(templates), expected)
        with tempfile.TemporaryDirectory() as folder:
            workspace = Path(folder)
            files = {
                "AGENTS.md": read(templates / "AGENTS.md"),
                "flow/01-name/BRIEF.md": re.sub(
                    r"Fill in: (a link)", r"[\1](../../kit/a.md)", read(templates / "BRIEF.md")
                ).replace("Fill in: `", "`"),
                "kit/a.md": "# Rules\n",
                "clients/hill-cafe.md": read(templates / "note.md"),
                "texts/(file).txt": "one\ntwo\nthree\nfour\n",
                "sources/lee.md": read(templates / "source-note.md"),
                "runs/2027-01-tour/run.md": read(templates / "run.md"),
                "runs/2027-01-tour/01-name/verdict.md": read(templates / "verdict.md"),
            }
            write_files(workspace, files)
            fill_gaps(workspace)
            result = run_main(TOOLS["check_links"], workspace)
            self.assertEqual(result.code, 0, f"\n{result.output}")
            self.assertEqual(find_workspace_problems(workspace), [])


if __name__ == "__main__":
    unittest.main()
