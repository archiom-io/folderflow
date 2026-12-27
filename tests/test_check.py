"""Tests for checking a workspace against folderflow rules (FSD-006)."""

import json
import re
import shutil
import tempfile
import time
import unittest
from pathlib import Path

from helpers import (
    ROOT,
    Result,
    git_repository,
    load_script,
    make_shortcut,
    run_main,
    write_files,
)

SCRIPTS = "skills/folderflow/scripts"
check = load_script(f"{SCRIPTS}/check.py")
new_run = load_script(f"{SCRIPTS}/new_run.py")
PRESETS = ROOT / "skills/folderflow/assets/presets"
LAYOUTS = ("video", "client-outreach", "research")

GOOD_BRIEF = (
    "# Draft\n\n"
    "## Reads\n\n"
    "- `inputs/`: the input notes.\n"
    "- [Voice](../../kit/voice.md)\n\n"
    "## Does\n\n"
    "1. Write the draft.\n\n"
    "## Writes\n\n"
    "- `01-draft/draft.md`: the draft.\n\n"
    "## Gate\n\n"
    "- Checker: person\n"
    "- The draft is clear.\n"
)

GOOD_ENTRY = "# Workspace\n\n## Where to go\n\n- [Kit](kit/)\n- [Flow](flow/)\n"


def _set_up_preset(preset: Path, workspace: Path) -> None:
    """Make a workspace from a preset, as test_presets.py does."""
    shutil.copytree(preset, workspace, ignore=shutil.ignore_patterns("preset.md"))
    (workspace / "entry.md").rename(workspace / "AGENTS.md")
    preset_text = (preset / "preset.md").read_text(encoding="utf-8")
    pieces = re.split(r"^## (.+)\n", preset_text, flags=re.MULTILINE)
    parts = dict(zip(pieces[1::2], pieces[2::2], strict=True))
    for item in re.findall(r"^(?:-|\d+\.) (.+)$", parts["Sets up"], re.MULTILINE):
        if folder := re.match(r"`([\w-]+/)`", item):
            (workspace / folder[1]).mkdir(exist_ok=True)
    for page in workspace.rglob("*.md"):
        text = page.read_text(encoding="utf-8")
        filled = re.sub(r"(?m)^((?:- )?)Fill in:.*$", r"\1Assumed: a made-up answer.", text)
        page.write_text(filled, encoding="utf-8", newline="\n")


class CheckTest(unittest.TestCase):
    """A test with an empty workspace of its own."""

    def setUp(self) -> None:
        """Create a temporary workspace folder."""
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name).resolve()

    def run_check(self, *arguments: str) -> Result:
        """Run check.py on this workspace."""
        return run_main(check, self.folder, *arguments)


class AllRules(CheckTest):
    """Running all rules, JSON output, empty folders and inner ones."""

    def test_every_rule_runs(self) -> None:
        """FSD-006.1: every rule reports in one run."""
        big = "# Entry\n\n- [Kit](kit/)\n\n" + ("a" * 4_100) + "\n"
        write_files(
            self.folder,
            {
                "AGENTS.md": big,
                "index.md": "- [A](more.md)\n- [B](kit/voice.md)\n",
                "more.md": "- [A](kit/voice.md)\n- [B](kit/other.md)\n",
                "kit/voice.md": "Fill in: how it sounds.\n",
                "kit/Voice.md": "Notes.\n",
                "kit/other.md": "Notes.\n",
                "flow/01-draft/BRIEF.md": "# Draft\n",
                "runs/r1/01-draft/verdict.md": "maybe\n",
            },
        )
        result = self.run_check("--json")
        self.assertEqual(result.code, 1)
        data = json.loads(result.output)
        rules = {item["rule"] for item in data["findings"]}
        self.assertEqual(
            rules,
            {"size", "depth", "brief", "verdict", "collision", "gap"},
        )

    def test_findings_name_their_rule(self) -> None:
        """FSD-006.1: JSON findings follow the documented schema."""
        write_files(
            self.folder,
            {
                "AGENTS.md": GOOD_ENTRY,
                "kit/voice.md": "Plain.\n",
                "flow/01-draft/BRIEF.md": GOOD_BRIEF,
            },
        )
        clean = self.run_check("--json")
        self.assertEqual(clean.code, 0)
        data = json.loads(clean.output)
        self.assertEqual(data["tool"], "check")
        self.assertEqual(data["format"], 1)
        self.assertTrue(data["ok"])
        self.assertEqual(data["checked"], {"files": 3, "stages": 1, "runs": 0})
        self.assertEqual(data["findings"], [])

        write_files(
            self.folder,
            {
                "flow/01-draft/BRIEF.md": (
                    "# Draft\n\n## Writes\n\n- [All](../../)\n\n"
                    "## Write scope\n\n- [All](../../)\n"
                )
            },
        )
        bad = json.loads(self.run_check("--json").output)
        self.assertFalse(bad["ok"])
        self.assertTrue(all(item["rule"] for item in bad["findings"]))
        self.assertIn("write-scope", {item["rule"] for item in bad["findings"]})

    def test_empty_folder_handling(self) -> None:
        """FSD-006.2, R2.02: empty folder fails unless allowed."""
        result = self.run_check()
        self.assertEqual(result.code, 1)
        self.assertIn(
            "AGENTS.md: there is no entry file. Every workspace starts with an AGENTS.md",
            result.output,
        )
        self.assertIn("1 finding. Checked 0 files, 0 stages, 0 runs.", result.output)
        self.assertIn(f"{self.folder}: no files, so nothing was checked", result.errors)

        allowed = self.run_check("--allow-empty")
        self.assertEqual(allowed.code, 0)
        self.assertIn("0 findings. Checked 0 files, 0 stages, 0 runs.", allowed.output)
        self.assertEqual(allowed.errors, "")

    def test_a_workspace_inside_is_skipped(self) -> None:
        """FSD-006.20, R2.08: inner workspace is skipped and named."""
        write_files(
            self.folder,
            {
                "AGENTS.md": GOOD_ENTRY + "- [Sub](sub/)\n",
                "kit/voice.md": "Plain.\n",
                "flow/01-draft/BRIEF.md": GOOD_BRIEF,
                "sub/AGENTS.md": "# Sub\n\nFill in: broken.\n",
                "sub/flow/01-x/BRIEF.md": "# Bad\n",
                "sub/runs/r1/01-x/verdict.md": "bad\n",
            },
        )
        result = self.run_check()
        self.assertEqual(result.code, 0, result.output + result.errors)
        self.assertNotIn("sub/", result.output)
        self.assertIn("Skipped (a workspace of its own): sub.", result.output)
        self.assertIn("0 findings. Checked 3 files, 1 stage, 0 runs.", result.output)

    def test_a_workspace_inside_only_passes_with_entry(self) -> None:
        """FSD-006.20, R2.08: subfolder without AGENTS.md is checked."""
        write_files(
            self.folder,
            {
                "AGENTS.md": GOOD_ENTRY + "- [Sub](sub/)\n",
                "kit/voice.md": "Plain.\n",
                "flow/01-draft/BRIEF.md": GOOD_BRIEF,
                "sub/note.md": "Fill in: gap.\n",
            },
        )
        result = self.run_check()
        self.assertEqual(result.code, 1)
        self.assertIn("sub/note.md:1: this gap isn't filled in yet: gap.", result.output)

    def test_unreadable_markdown_is_a_finding_and_checks_go_on(self) -> None:
        """FSD-006.1, R2.01: non-UTF-8 file reports rule read."""
        write_files(
            self.folder,
            {
                "AGENTS.md": GOOD_ENTRY,
                "kit/voice.md": "Fill in: still found.\n",
                "flow/01-draft/BRIEF.md": GOOD_BRIEF,
            },
        )
        (self.folder / "kit/bad.md").write_bytes(b"\xff\xfe\x00")
        result = self.run_check("--json")
        self.assertEqual(result.code, 1)
        findings = json.loads(result.output)["findings"]
        self.assertEqual(
            {(item["rule"], item["path"]) for item in findings},
            {("read", "kit/bad.md"), ("gap", "kit/voice.md")},
        )

    def test_missing_entry_still_runs_other_rules(self) -> None:
        """FSD-006.1, FSD-006.2: other rules run without AGENTS.md."""
        write_files(self.folder, {"kit/voice.md": "Fill in: tone.\n"})
        result = self.run_check("--json")
        self.assertEqual(result.code, 1)
        findings = json.loads(result.output)["findings"]
        rules = {(item["rule"], item["path"]) for item in findings}
        self.assertEqual(rules, {("entry", "AGENTS.md"), ("gap", "kit/voice.md")})

    def test_presets_pass_check(self) -> None:
        """FSD-006.1, R10.01: all three presets give zero findings."""
        for name in LAYOUTS:
            with self.subTest(preset=name), tempfile.TemporaryDirectory() as folder:
                workspace = Path(folder) / name
                _set_up_preset(PRESETS / name, workspace)
                result = run_main(check, workspace)
                self.assertEqual(result.code, 0, f"\n{name}:\n{result.output}{result.errors}")
                self.assertIn("0 findings.", result.output)


class EntryAndSize(CheckTest):
    """Rules entry (FSD-006.2, FSD-006.3) and size (FSD-006.4)."""

    def test_entry_file_is_there_and_leads_somewhere(self) -> None:
        """FSD-006.2: entry linking to existing item passes."""
        write_files(
            self.folder,
            {
                "AGENTS.md": "# Top\n\n- [Notes](notes/)\n",
                "notes/a.md": "Hello.\n",
            },
        )
        self.assertEqual(self.run_check().code, 0)

    def test_missing_entry_file_fails(self) -> None:
        """FSD-006.2: missing, self-only, or broken entry fails."""
        write_files(self.folder, {"notes/a.md": "Hello.\n"})
        result = self.run_check()
        self.assertEqual(result.code, 1)
        self.assertIn(
            "AGENTS.md: there is no entry file. Every workspace starts with an AGENTS.md"
            " at the top.",
            result.output,
        )

        for content in (
            "# Top\n\nNo links here.\n",
            "# Top\n\n- [Self](AGENTS.md)\n- [Sec](#top)\n",
            "# Top\n\n- [Gone](missing.md)\n",
            "# Top\n\n- [Web](https://example.com)\n",
        ):
            with self.subTest(content=content):
                write_files(self.folder, {"AGENTS.md": content})
                result = self.run_check()
                self.assertEqual(result.code, 1)
                self.assertIn(
                    'AGENTS.md: this file doesn\'t lead anywhere. Add a "Where to go"'
                    " section with links.",
                    result.output,
                )

    def test_entry_file_link_to_shortcut_outside_does_not_count(self) -> None:
        """FSD-006.2, R2.08: shortcut outside is not a valid target."""
        with tempfile.TemporaryDirectory() as outside:
            target = Path(outside) / "out.md"
            target.write_text("Outside.\n", encoding="utf-8")
            write_files(self.folder, {"AGENTS.md": "# Top\n\n- [Out](out.md)\n"})
            make_shortcut(self.folder / "out.md", target)
            result = self.run_check()
            self.assertEqual(result.code, 1)
            self.assertIn("doesn't lead anywhere", result.output)

    def test_a_pointer_file_passes(self) -> None:
        """FSD-006.3: pointer file or half-matching file passes."""
        write_files(
            self.folder,
            {
                "AGENTS.md": "# Title\n\nLine one\nLine two\n- [A](a.md)\n",
                "CLAUDE.md": "@AGENTS.md\n",
                "half.md": "# Title\n\nLine one\n",
                "a.md": "Note.\n",
            },
        )
        result = self.run_check()
        self.assertEqual(result.code, 0, result.output)

    def test_a_copy_fails(self) -> None:
        """FSD-006.3: file repeating over half of lines fails."""
        write_files(
            self.folder,
            {
                "AGENTS.md": "# Title\n\n  Line one  \n\nLine two\n- [A](a.md)\n",
                "CLAUDE.md": "# Title\nLine one\nLine two\n",
                "a.md": "Note.\n",
            },
        )
        result = self.run_check()
        self.assertEqual(result.code, 1)
        expected = (
            "CLAUDE.md: this looks like a copy of AGENTS.md."
            " Replace its text with one line: @AGENTS.md"
        )
        self.assertIn(expected, result.output)

    def test_a_file_at_its_budget_passes(self) -> None:
        """FSD-006.4: entry and brief at 4,096 bytes pass."""
        prefix = "# Top\n\n- [Flow](flow/)\n\n"
        entry = prefix + "a" * (4_096 - len(prefix.encode("utf-8")))
        brief = GOOD_BRIEF + "b" * (4_096 - len(GOOD_BRIEF.encode("utf-8")))
        write_files(
            self.folder,
            {
                "AGENTS.md": entry,
                "kit/voice.md": "Plain.\n",
                "flow/01-draft/BRIEF.md": brief,
            },
        )
        self.assertEqual(self.run_check().code, 0)

    def test_one_byte_more_fails(self) -> None:
        """FSD-006.4: 4,097 bytes on disk fails for entry and brief."""
        prefix = "# Top\n\n- [Flow](flow/)\n\n"
        entry = prefix + "a" * (4_097 - len(prefix.encode("utf-8")))
        brief = GOOD_BRIEF + "b" * (4_097 - len(GOOD_BRIEF.encode("utf-8")))
        write_files(
            self.folder,
            {
                "AGENTS.md": entry,
                "kit/voice.md": "Plain.\n",
                "flow/01-draft/BRIEF.md": brief,
            },
        )
        result = self.run_check()
        self.assertEqual(result.code, 1)
        self.assertIn(
            "AGENTS.md: this file is 4,097 bytes, and the limit is 4,096."
            " Move details into a file it links to.",
            result.output,
        )
        self.assertIn(
            "flow/01-draft/BRIEF.md: this file is 4,097 bytes, and the limit is 4,096."
            " Move details into a file it links to.",
            result.output,
        )

    def test_crlf_bytes_count_on_disk(self) -> None:
        """FSD-006.4: Windows CRLF line endings count on disk."""
        prefix = "# Top\r\n\r\n- [A](a.md)\r\n\r\n"
        text = prefix + "x" * (4_097 - len(prefix.encode("utf-8")))
        (self.folder / "AGENTS.md").write_bytes(text.encode("utf-8"))
        write_files(self.folder, {"a.md": "Note.\n"})
        result = self.run_check()
        self.assertEqual(result.code, 1)
        self.assertIn("4,097 bytes, and the limit is 4,096", result.output)


class DepthRule(CheckTest):
    """Rule depth (FSD-006.5)."""

    def test_entry_to_listing_to_note_passes(self) -> None:
        """FSD-006.5: entry to listing to note passes."""
        write_files(
            self.folder,
            {
                "AGENTS.md": "# Top\n\n- [Clients](clients/_listing.md)\n",
                "clients/_listing.md": (
                    "# Clients\n\n| Name |\n|---|\n| [A](a.md) |\n| [Back](../AGENTS.md) |\n"
                ),
                "clients/a.md": "# A\n\nThis note describes client A.\n\n- [Top](#a)\n",
            },
        )
        result = self.run_check()
        self.assertEqual(result.code, 0, result.output)

    def test_router_to_router_fails(self) -> None:
        """FSD-006.5: router linking to another router fails once."""
        write_files(
            self.folder,
            {
                "AGENTS.md": "# Top\n\n- [A](a.md)\n",
                "index.md": (
                    "# Index\n\n"
                    "- [More](more.md)\n"
                    "- [Again](more.md)\n"
                    "- [A](a.md)\n"
                    "- [Back](AGENTS.md)\n"
                    "- [Self](index.md)\n"
                ),
                "more.md": ("More\n====\n\n| Item |\n|---|\n| [A](a.md) |\n| [B](b.md) |\n"),
                "a.md": "Plain note.\n",
                "b.md": "Plain note.\n",
            },
        )
        result = self.run_check()
        self.assertEqual(result.code, 1)
        expected = (
            "index.md:3: this file only leads to other files, and so does more.md."
            " Link to more.md from AGENTS.md instead."
        )
        self.assertEqual(result.output.count("and so does more.md"), 1)
        self.assertIn(expected, result.output)
        self.assertNotIn("and so does AGENTS.md", result.output)
        self.assertNotIn("and so does index.md", result.output)

    def test_entry_to_non_listing_router_fails(self) -> None:
        """FSD-006.5: entry linking to non-listing router fails."""
        write_files(
            self.folder,
            {
                "AGENTS.md": "# Top\n\n- [More](more.md)\n",
                "more.md": "- [A](a.md)\n- [B](b.md)\n",
                "a.md": "Plain.\n",
                "b.md": "Plain.\n",
            },
        )
        result = self.run_check()
        self.assertEqual(result.code, 1)
        self.assertIn("AGENTS.md:3: this file only leads to other files", result.output)

    def test_listing_to_listing_fails(self) -> None:
        """FSD-006.5: listing linking to another listing fails."""
        write_files(
            self.folder,
            {
                "AGENTS.md": "# Top\n\n- [A](a/_listing.md)\n",
                "a/_listing.md": "- [B](../b/_listing.md)\n",
                "b/_listing.md": "- [Note](note.md)\n",
                "b/note.md": "Plain.\n",
            },
        )
        result = self.run_check()
        self.assertEqual(result.code, 1)
        self.assertIn("a/_listing.md:1: this file only leads to other files", result.output)

    def test_runs_files_are_not_routers(self) -> None:
        """FSD-006.5: files under runs/ are not treated as routers."""
        write_files(
            self.folder,
            {
                "AGENTS.md": "# Top\n\n- [Work](runs/r1/index.md)\n",
                "runs/r1/index.md": "- [A](../../a.md)\n- [B](../../b.md)\n",
                "a.md": "Plain.\n",
                "b.md": "Plain.\n",
            },
        )
        self.assertEqual(self.run_check().code, 0)

    def test_one_link_file_and_prose_file_are_not_routers(self) -> None:
        """FSD-006.5: one link or prose keeps a file from routing."""
        write_files(
            self.folder,
            {
                "AGENTS.md": "# Top\n\n- [One](one.md)\n- [Prose](prose.md)\n",
                "one.md": "# One\n\n- [A](a.md)\n",
                "prose.md": "# Prose\n\nSome text.\n\n- [A](a.md)\n- [B](b.md)\n",
                "a.md": "Plain.\n",
                "b.md": "Plain.\n",
            },
        )
        self.assertEqual(self.run_check().code, 0)


class BriefAndWriteScopeRules(CheckTest):
    """Rules brief (FSD-006.6-9) and write-scope (FSD-006.10-11)."""

    def test_a_whole_brief_passes(self) -> None:
        """FSD-006.6, FSD-006.7, FSD-006.8, FSD-006.9: whole brief."""
        write_files(
            self.folder,
            {
                "AGENTS.md": GOOD_ENTRY,
                "kit/voice.md": "Plain.\n",
                "flow/01-draft/BRIEF.md": GOOD_BRIEF,
            },
        )
        result = self.run_check()
        self.assertEqual(result.code, 0, result.output)
        self.assertIn("0 findings. Checked 3 files, 1 stage, 0 runs.", result.output)

    def test_each_missing_part_fails(self) -> None:
        """FSD-006.6: missing brief and each missing part fail."""
        write_files(
            self.folder,
            {
                "AGENTS.md": GOOD_ENTRY,
                "kit/voice.md": "Plain.\n",
                "flow/01-draft/BRIEF.md": GOOD_BRIEF,
                "flow/02-script/notes.txt": "Empty stage without brief.\n",
            },
        )
        no_brief = self.run_check()
        self.assertEqual(no_brief.code, 1)
        self.assertIn("flow/02-script: this stage has no brief. Add a BRIEF.md.", no_brief.output)

        (self.folder / "flow/02-script/notes.txt").unlink()
        (self.folder / "flow/02-script").rmdir()
        for heading, section, message in (
            (
                "Reads",
                "## Reads\n\n- `inputs/`: the input notes.\n- [Voice](../../kit/voice.md)\n\n",
                'nothing says what this stage reads. Add a "Reads" section with a list.',
            ),
            (
                "Does",
                "## Does\n\n1. Write the draft.\n\n",
                'nothing says what this stage does. Add a "Does" section with a list.',
            ),
            (
                "Writes",
                "## Writes\n\n- `01-draft/draft.md`: the draft.\n\n",
                'nothing says what this stage writes. Add a "Writes" section with a list.',
            ),
            (
                "Gate",
                "## Gate\n\n- Checker: person\n- The draft is clear.\n",
                'nothing says how this stage is checked. Add a "Gate" section with a list.',
            ),
        ):
            with self.subTest(missing=heading):
                write_files(
                    self.folder, {"flow/01-draft/BRIEF.md": GOOD_BRIEF.replace(section, "")}
                )
                result = self.run_check()
                self.assertEqual(result.code, 1)
                self.assertIn(f"flow/01-draft/BRIEF.md: {message}", result.output)

    def test_a_line_without_a_file_fails(self) -> None:
        """FSD-006.7: Reads or Writes line without file fails."""
        bad_brief = GOOD_BRIEF.replace(
            "- `inputs/`: the input notes.", "- Some notes without a path."
        ).replace("- `01-draft/draft.md`: the draft.", "- `draft.md` without a slash.")
        write_files(
            self.folder,
            {
                "AGENTS.md": GOOD_ENTRY,
                "kit/voice.md": "Plain.\n",
                "flow/01-draft/BRIEF.md": bad_brief,
            },
        )
        result = self.run_check()
        self.assertEqual(result.code, 1)
        expected = (
            "this line names no file or folder."
            " Add a link, or a path in `code` with a slash in it."
        )
        self.assertIn(f"flow/01-draft/BRIEF.md:5: {expected}", result.output)
        self.assertIn(f"flow/01-draft/BRIEF.md:14: {expected}", result.output)

    def test_a_line_with_link_or_code_path_passes(self) -> None:
        """FSD-006.7: web link does not count, file link does."""
        bad_brief = GOOD_BRIEF.replace(
            "- [Voice](../../kit/voice.md)", "- [Web](https://example.com)"
        )
        write_files(
            self.folder,
            {
                "AGENTS.md": GOOD_ENTRY,
                "kit/voice.md": "Plain.\n",
                "flow/01-draft/BRIEF.md": bad_brief,
            },
        )
        result = self.run_check()
        self.assertEqual(result.code, 1)
        expected = "flow/01-draft/BRIEF.md:6: this line names no file or folder."
        self.assertIn(expected, result.output)

    def test_a_gate_without_a_checker_fails(self) -> None:
        """FSD-006.8: gate without Checker line fails."""
        bad_brief = GOOD_BRIEF.replace("- Checker: person\n", "")
        write_files(
            self.folder,
            {
                "AGENTS.md": GOOD_ENTRY,
                "kit/voice.md": "Plain.\n",
                "flow/01-draft/BRIEF.md": bad_brief,
            },
        )
        result = self.run_check()
        self.assertEqual(result.code, 1)
        expected = (
            "flow/01-draft/BRIEF.md: the gate doesn't say who checks."
            " Start its list with `Checker: person`, `Checker: script` or `Checker: model`."
        )
        self.assertIn(expected, result.output)

    def test_a_gate_without_a_condition_fails(self) -> None:
        """FSD-006.8: gate with only Checker line fails."""
        bad_brief = GOOD_BRIEF.replace("- The draft is clear.\n", "")
        write_files(
            self.folder,
            {
                "AGENTS.md": GOOD_ENTRY,
                "kit/voice.md": "Plain.\n",
                "flow/01-draft/BRIEF.md": bad_brief,
            },
        )
        result = self.run_check()
        self.assertEqual(result.code, 1)
        expected = (
            "flow/01-draft/BRIEF.md: the gate doesn't say what has to be true."
            " Add a line below the checker."
        )
        self.assertIn(expected, result.output)

    def test_two_stages_with_one_number_fail(self) -> None:
        """FSD-006.9: stages sharing a number are all named."""
        write_files(
            self.folder,
            {
                "AGENTS.md": GOOD_ENTRY,
                "kit/voice.md": "Plain.\n",
                "flow/02-script/BRIEF.md": GOOD_BRIEF.replace("01-draft/", "02-script/"),
                "flow/02-draft/BRIEF.md": GOOD_BRIEF.replace("01-draft/", "02-draft/"),
                "flow/02-extra/BRIEF.md": GOOD_BRIEF.replace("01-draft/", "02-extra/"),
            },
        )
        result = self.run_check()
        self.assertEqual(result.code, 1)
        expected = (
            "flow: 02-draft, 02-extra and 02-script have the same number,"
            " so their order isn't clear."
        )
        self.assertIn(expected, result.output)

    def test_writing_inside_the_scope_passes(self) -> None:
        """FSD-006.10: stage folder and linked scope pass."""
        brief = GOOD_BRIEF.replace(
            "- `01-draft/draft.md`: the draft.",
            "- `01-draft/sub/../draft.md`: the draft.\n- Update [Clients](../../clients/acme.md).",
        )
        brief += "\n## Write scope\n\n- [Clients](../../clients/)\n"
        write_files(
            self.folder,
            {
                "AGENTS.md": GOOD_ENTRY + "- [Clients](clients/)\n",
                "kit/voice.md": "Plain.\n",
                "clients/acme.md": "Acme.\n",
                "flow/01-draft/BRIEF.md": brief,
            },
        )
        self.assertEqual(self.run_check().code, 0)

    def test_writing_outside_the_scope_fails(self) -> None:
        """FSD-006.10: escaping code path or unlinked target fails."""
        brief = GOOD_BRIEF.replace(
            "- `01-draft/draft.md`: the draft.",
            "- `01-draft/../02-other/draft.md`: escaped.\n- Update [Clients](../../clients/).",
        )
        brief += "\n## Write scope\n\n- `clients/`: not a link.\n"
        write_files(
            self.folder,
            {
                "AGENTS.md": GOOD_ENTRY + "- [Clients](clients/)\n",
                "kit/voice.md": "Plain.\n",
                "clients/acme.md": "Acme.\n",
                "flow/01-draft/BRIEF.md": brief,
            },
        )
        result = self.run_check()
        self.assertEqual(result.code, 1)
        self.assertIn(
            "flow/01-draft/BRIEF.md:14: `01-draft/../02-other/draft.md` isn't in this brief's"
            ' "Write scope". Add it there, or write to `01-draft/`.',
            result.output,
        )
        self.assertIn(
            "flow/01-draft/BRIEF.md:15: `../../clients/` isn't in this brief's"
            ' "Write scope". Add it there, or write to `01-draft/`.',
            result.output,
        )

    def test_a_scope_that_is_too_wide_fails(self) -> None:
        """FSD-006.11: workspace, runs, flow and parents fail."""
        for target in ("../../", "../../runs/", "../../runs/r1/", "../", "../01-draft/"):
            with self.subTest(target=target):
                brief = GOOD_BRIEF + f"\n## Write scope\n\n- [Bad]({target})\n"
                write_files(
                    self.folder,
                    {
                        "AGENTS.md": GOOD_ENTRY,
                        "kit/voice.md": "Plain.\n",
                        "flow/01-draft/BRIEF.md": brief,
                    },
                )
                result = self.run_check()
                self.assertEqual(result.code, 1)
                expected = (
                    f"`{target}` is too wide: a stage never writes to the whole workspace,"
                    " to other runs or to its own instructions."
                )
                self.assertIn(expected, result.output)

    def test_nested_flow_parent_scope_fails(self) -> None:
        """FSD-006.11: folder holding a nested flow is too wide."""
        brief = GOOD_BRIEF.replace("../../kit/", "../../../kit/")
        brief += "\n## Write scope\n\n- [Parent](../../)\n"
        write_files(
            self.folder,
            {
                "AGENTS.md": "# Top\n\n- [Work](work/)\n- [Kit](kit/)\n",
                "kit/voice.md": "Plain.\n",
                "work/flow/01-draft/BRIEF.md": brief,
            },
        )
        result = self.run_check()
        self.assertEqual(result.code, 1)
        self.assertIn("`../../` is too wide", result.output)

    def test_top_level_flow_and_multiple_flows(self) -> None:
        """FSD-006.6, FSD-006.11: top-level and several flows work."""
        brief = GOOD_BRIEF.replace("../../kit/", "../kit/")
        brief += "\n## Write scope\n\n- [Clients](../clients/)\n"
        write_files(
            self.folder,
            {
                "AGENTS.md": "# Top\n\n- [Kit](kit/)\n- [Clients](clients/)\n",
                "kit/voice.md": "Plain.\n",
                "clients/a.md": "A.\n",
                "01-draft/BRIEF.md": brief,
                "alpha/01-one/BRIEF.md": GOOD_BRIEF.replace("../../kit/", "../../kit/").replace(
                    "01-draft/", "01-one/"
                ),
            },
        )
        result = self.run_check()
        self.assertEqual(result.code, 0, result.output)
        self.assertIn("0 findings. Checked 5 files, 2 stages, 0 runs.", result.output)


class VerdictRules(CheckTest):
    """Rule verdict (FSD-006.12, FSD-006.13, FSD-006.14)."""

    def test_verdict_first_lines(self) -> None:
        """FSD-006.12: pass and fail pass, unclear lines fail."""
        write_files(
            self.folder,
            {
                "AGENTS.md": GOOD_ENTRY,
                "kit/voice.md": "Plain.\n",
                "flow/01-draft/BRIEF.md": GOOD_BRIEF,
                "flow/02-edit/BRIEF.md": GOOD_BRIEF.replace("01-draft/", "02-edit/"),
                "runs/r1/01-draft/verdict.md": "\ufeffpass   \r\nChecked.\r\n",
                "runs/r1/02-edit/verdict.md": "fail: missing source\n",
            },
        )
        self.assertEqual(self.run_check().code, 0)

        for bad in ("PASS\n", "passed\n", "pass, ok\n", "fail\n", "fail:   \n", "\n"):
            with self.subTest(bad=bad):
                write_files(self.folder, {"runs/r1/02-edit/verdict.md": bad})
                result = self.run_check()
                self.assertEqual(result.code, 1)
                expected = (
                    "runs/r1/02-edit/verdict.md:1: the first line has to be `pass` or `fail: `"
                    " and the reason, and nothing else."
                )
                self.assertIn(expected, result.output)

    def test_a_stage_after_a_fail_is_a_finding(self) -> None:
        """FSD-006.13: files after failed or unclear stage fail."""
        write_files(
            self.folder,
            {
                "AGENTS.md": GOOD_ENTRY,
                "kit/voice.md": "Plain.\n",
                "flow/01-find/BRIEF.md": GOOD_BRIEF.replace("01-draft/", "01-find/"),
                "flow/02-draft/BRIEF.md": GOOD_BRIEF.replace("01-draft/", "02-draft/"),
                "flow/03-follow-up/BRIEF.md": GOOD_BRIEF.replace("01-draft/", "03-follow-up/"),
                "runs/r1/01-find/verdict.md": "pass\n",
                "runs/r1/02-draft/verdict.md": "fail: bad tone\n",
                "runs/r1/03-follow-up/note.md": "Started too early.\n",
            },
        )
        result = self.run_check()
        self.assertEqual(result.code, 1)
        self.assertIn(
            "runs/r1/02-draft/verdict.md: 03-follow-up has begun, but 02-draft failed its gate.",
            result.output,
        )

        write_files(self.folder, {"runs/r1/02-draft/verdict.md": "maybe\n"})
        unclear = self.run_check()
        self.assertEqual(unclear.code, 1)
        self.assertIn(
            "runs/r1/02-draft/verdict.md: 03-follow-up has begun,"
            " but 02-draft hasn't passed its gate.",
            unclear.output,
        )

    def test_a_stage_after_no_verdict_is_a_finding(self) -> None:
        """FSD-006.13: files after missing verdict fail."""
        write_files(
            self.folder,
            {
                "AGENTS.md": GOOD_ENTRY,
                "kit/voice.md": "Plain.\n",
                "flow/02-draft/BRIEF.md": GOOD_BRIEF.replace("01-draft/", "02-draft/"),
                "flow/03-follow-up/BRIEF.md": GOOD_BRIEF.replace("01-draft/", "03-follow-up/"),
                "runs/r1/02-draft/out.md": "No verdict.\n",
                "runs/r1/03-follow-up/out.md": "Started.\n",
            },
        )
        result = self.run_check()
        self.assertEqual(result.code, 1)
        self.assertIn(
            "runs/r1/02-draft: 03-follow-up has begun, but 02-draft has no verdict.",
            result.output,
        )

    def test_empty_stage_folder_and_removed_stage_ignored(self) -> None:
        """FSD-006.13: empty later stage or unknown stage passes."""
        write_files(
            self.folder,
            {
                "AGENTS.md": GOOD_ENTRY,
                "kit/voice.md": "Plain.\n",
                "flow/01-draft/BRIEF.md": GOOD_BRIEF,
                "flow/02-edit/BRIEF.md": GOOD_BRIEF.replace("01-draft/", "02-edit/"),
                "runs/r1/01-draft/verdict.md": "fail: stop\n",
                "runs/r1/99-old/note.md": "Not in flow.\n",
            },
        )
        (self.folder / "runs/r1/02-edit").mkdir(parents=True)
        self.assertEqual(self.run_check().code, 0)

    def test_unknown_flow_orders_run_folders(self) -> None:
        """FSD-006.13: unknown flow uses run's numbered folders."""
        write_files(
            self.folder,
            {
                "AGENTS.md": "# Top\n\n- [Kit](kit/)\n",
                "kit/voice.md": "Plain.\n",
                "alpha/01-a/BRIEF.md": GOOD_BRIEF.replace("01-draft/", "01-a/"),
                "beta/01-b/BRIEF.md": GOOD_BRIEF.replace("01-draft/", "01-b/"),
                "runs/r1/01-a/verdict.md": "fail: stop\n",
                "runs/r1/02-b/out.md": "Started.\n",
            },
        )
        result = self.run_check()
        self.assertEqual(result.code, 1)
        self.assertIn(
            "runs/r1/01-a/verdict.md: 02-b has begun, but 01-a failed its gate.",
            result.output,
        )

    def test_a_pass_without_its_output_fails(self) -> None:
        """FSD-006.14: passed stage without output or dir fails."""
        brief = GOOD_BRIEF.replace(
            "- `01-draft/draft.md`: the draft.",
            "- `01-draft/draft.md`: the draft.\n- `01-draft/messages/`: folder.",
        )
        write_files(
            self.folder,
            {
                "AGENTS.md": GOOD_ENTRY,
                "kit/voice.md": "Plain.\n",
                "flow/01-draft/BRIEF.md": brief,
            },
        )
        self.assertEqual(run_main(new_run, self.folder, "r1").code, 0)
        write_files(self.folder, {"runs/r1/01-draft/verdict.md": "pass\n"})
        result = self.run_check()
        self.assertEqual(result.code, 1)
        self.assertIn(
            "runs/r1/01-draft/verdict.md: this stage passed, but 01-draft/draft.md isn't there.",
            result.output,
        )
        self.assertIn(
            "runs/r1/01-draft/verdict.md: this stage passed, but 01-draft/messages/ isn't there.",
            result.output,
        )

        # An empty folder counts as there.
        write_files(self.folder, {"runs/r1/01-draft/draft.md": "Done.\n"})
        (self.folder / "runs/r1/01-draft/messages").mkdir()
        self.assertEqual(self.run_check().code, 0)

    def test_old_runs_survive_a_new_brief(self) -> None:
        """FSD-006.14: changed brief skips output check."""
        write_files(
            self.folder,
            {
                "AGENTS.md": GOOD_ENTRY,
                "kit/voice.md": "Plain.\n",
                "flow/01-draft/BRIEF.md": GOOD_BRIEF,
            },
        )
        self.assertEqual(run_main(new_run, self.folder, "r1").code, 0)
        write_files(
            self.folder,
            {
                "runs/r1/01-draft/verdict.md": "pass\n",
                "flow/01-draft/BRIEF.md": GOOD_BRIEF.replace(
                    "The draft is clear.", "The draft is very clear."
                ),
            },
        )
        self.assertEqual(self.run_check().code, 0)


class CollisionAndGapRules(CheckTest):
    """Rules collision (FSD-006.15) and gap (FSD-006.19)."""

    def test_names_that_clash_fail(self) -> None:
        """FSD-006.15: capitals, accents and skipped names clash."""
        write_files(
            self.folder,
            {
                "AGENTS.md": GOOD_ENTRY,
                "kit/Voice.md": "A.\n",
                "kit/voice.md": "B.\n",
                "kit/caf\u00e9.md": "NFC.\n",
                "kit/cafe\u0301.md": "NFD.\n",
                "flow/01-draft/BRIEF.md": GOOD_BRIEF,
            },
        )
        if len(list((self.folder / "kit").iterdir())) < 4:
            self.skipTest("this disk cannot store names that differ only in case or accent")
        result = self.run_check()
        self.assertEqual(result.code, 1)
        self.assertIn(
            "kit/voice.md: Windows and most Macs can't keep this next to Voice.md:"
            " only capitals or accents tell them apart. Rename one.",
            result.output,
        )
        self.assertIn(
            "kit/caf\u00e9.md: Windows and most Macs can't keep this next to cafe\u0301.md:"
            " only capitals or accents tell them apart. Rename one.",
            result.output,
        )

    def test_strasse_is_not_strasze(self) -> None:
        """FSD-006.15: Straße and Strasse stay two separate names."""
        write_files(
            self.folder,
            {
                "AGENTS.md": GOOD_ENTRY,
                "kit/Stra\u00dfe.md": "A.\n",
                "kit/Strasse.md": "B.\n",
                "flow/01-draft/BRIEF.md": GOOD_BRIEF,
            },
        )
        self.assertEqual(self.run_check().code, 0)

    def test_skipped_name_can_collide(self) -> None:
        """FSD-006.15: skipped gitignored name still collides."""
        with git_repository() as folder:
            write_files(
                folder,
                {
                    ".gitignore": "Secret.md\n",
                    "AGENTS.md": "# Top\n\n- [Notes](notes/)\n",
                    "notes/a.md": "A.\n",
                    "Secret.md": "Hidden.\n",
                    "secret.md": "Shown.\n",
                },
            )
            if not ((folder / "Secret.md").exists() and (folder / "secret.md").exists()):
                self.skipTest("this disk cannot store names that differ only in case")
            result = run_main(check, folder)
            self.assertEqual(result.code, 1)
            self.assertIn(
                "secret.md: Windows and most Macs can't keep this next to Secret.md", result.output
            )

    def test_an_open_gap_fails(self) -> None:
        """FSD-006.19: open gaps fail outside runs, not in code."""
        write_files(
            self.folder,
            {
                "AGENTS.md": GOOD_ENTRY,
                "kit/voice.md": (
                    "# Voice\n\n"
                    "Fill in: how the channel sounds, in three lines.\n"
                    "- Fill in:\n"
                    "fill in: lower case is fine.\n"
                    "```md\n"
                    "Fill in: inside code.\n"
                    "```\n"
                    "<!-- Fill in: inside comment. -->\n"
                ),
                "runs/r1/01-draft/note.md": "Fill in: inside a run.\n",
                "flow/01-draft/BRIEF.md": GOOD_BRIEF,
            },
        )
        result = self.run_check()
        self.assertEqual(result.code, 1)
        self.assertIn(
            "kit/voice.md:3: this gap isn't filled in yet:"
            " how the channel sounds, in three lines.",
            result.output,
        )
        self.assertIn("kit/voice.md:4: this gap isn't filled in yet.", result.output)
        self.assertNotIn("lower case", result.output)
        self.assertNotIn("inside code", result.output)
        self.assertNotIn("inside comment", result.output)
        self.assertNotIn("inside a run", result.output)

    def test_no_gap_passes(self) -> None:
        """FSD-006.19: filled text passes."""
        write_files(
            self.folder,
            {
                "AGENTS.md": GOOD_ENTRY,
                "kit/voice.md": "Speak plainly.\n",
                "flow/01-draft/BRIEF.md": GOOD_BRIEF,
            },
        )
        self.assertEqual(self.run_check().code, 0)


class EdgeCases(CheckTest):
    """Spaces, non-Latin names, odd files and performance."""

    def test_names_with_spaces_and_scripts(self) -> None:
        """FSD-006.2, FSD-002.14: spaces and Unicode links work."""
        write_files(
            self.folder,
            {
                "AGENTS.md": "# Top\n\n- [Café](caf%C3%A9%20notes.md)\n- [日本語](日本語.md)\n",
                "café notes.md": "Hola, ¿qué tal? Straße.\n",
                "日本語.md": "日本語のメモ。\n",
            },
        )
        self.assertEqual(self.run_check().code, 0)

    def test_odd_file_is_fast(self) -> None:
        """FSD-002.19: half-open marks take under a second."""
        odd = "[a](b" * 5_000 + "<!-- " + "`" * 5_000 + "\n"
        write_files(
            self.folder,
            {
                "AGENTS.md": "# Top\n\n- [Odd](odd.md)\n",
                "odd.md": odd,
            },
        )
        start = time.monotonic()
        result = self.run_check()
        elapsed = time.monotonic() - start
        self.assertEqual(result.code, 0)
        self.assertLess(elapsed, 1.0)

    def test_check_changes_nothing(self) -> None:
        """FSD-006.1: running check leaves every file untouched."""
        write_files(
            self.folder,
            {
                "AGENTS.md": GOOD_ENTRY,
                "kit/voice.md": "Plain.\n",
                "flow/01-draft/BRIEF.md": GOOD_BRIEF,
            },
        )
        before = {
            path.relative_to(self.folder).as_posix(): path.read_bytes()
            for path in sorted(self.folder.rglob("*"))
            if path.is_file()
        }
        self.assertEqual(self.run_check().code, 0)
        after = {
            path.relative_to(self.folder).as_posix(): path.read_bytes()
            for path in sorted(self.folder.rglob("*"))
            if path.is_file()
        }
        self.assertEqual(after, before)


if __name__ == "__main__":
    unittest.main()
