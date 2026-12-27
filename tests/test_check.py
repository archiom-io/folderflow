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
check_links = load_script(f"{SCRIPTS}/check_links.py")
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
        expected = (
            "AGENTS.md:3: more.md only leads to other files."
            " Link to those files from here instead."
        )
        self.assertIn(expected, result.output)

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

    def test_wide_scope_reports_once_for_covered_write_link(self) -> None:
        """FSD-006.11: wide scope gives one finding, not two."""
        brief = (
            "# Draft\n\n## Reads\n\n- `inputs/`\n\n## Does\n\n- Draft.\n\n"
            "## Writes\n\n- [All](../../)\n\n## Gate\n\n"
            "- Checker: person\n- Good.\n\n## Write scope\n\n- [All](../../)\n"
        )
        write_files(
            self.folder,
            {
                "AGENTS.md": GOOD_ENTRY,
                "kit/voice.md": "Plain.\n",
                "flow/01-draft/BRIEF.md": brief,
            },
        )
        result = self.run_check("--json")
        self.assertEqual(result.code, 1)
        findings = [
            item for item in json.loads(result.output)["findings"] if item["rule"] == "write-scope"
        ]
        self.assertEqual(len(findings), 1)
        self.assertIn("is too wide", findings[0]["message"])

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

    def test_wide_scope_reports_once_for_covered_write_link(self) -> None:
        """FSD-006.11: wide scope gives one finding, not two."""
        brief = (
            "# Draft\n\n## Reads\n\n- `inputs/`\n\n## Does\n\n- Draft.\n\n"
            "## Writes\n\n- [All](../../)\n\n## Gate\n\n"
            "- Checker: person\n- Good.\n\n## Write scope\n\n- [All](../../)\n"
        )
        write_files(
            self.folder,
            {
                "AGENTS.md": GOOD_ENTRY,
                "kit/voice.md": "Plain.\n",
                "flow/01-draft/BRIEF.md": brief,
            },
        )
        result = self.run_check("--json")
        self.assertEqual(result.code, 1)
        findings = [
            item for item in json.loads(result.output)["findings"] if item["rule"] == "write-scope"
        ]
        self.assertEqual(len(findings), 1)
        self.assertIn("is too wide", findings[0]["message"])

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
        start = time.process_time()
        result = self.run_check()
        elapsed = time.process_time() - start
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


MOVE_LIST_EXAMPLE = """---
backup: my-clients-copy, next to this folder
approved: no
---

# Move list

## Moves

| From | To | Linked from |
|---|---|---|
| `readme.md` | `AGENTS.md` | |
| `notes/` | `clients/` | `readme.md` |
| `final v2.docx` | `kit/offer.docx` | |

## Rewritten

- `readme.md`: becomes the entry file.

## Name clashes

None.

## Protected files

- `receipts/`: the bookkeeper's.

## How to go back

1. Rename this folder to `my-clients-new`.
2. Rename the copy `my-clients-copy` to `my-clients`.
"""


def _record_links(workspace: Path) -> None:
    """Create _adopt/links-before.json using check_links.py."""
    adopt = workspace / "_adopt"
    adopt.mkdir(exist_ok=True)
    result = run_main(
        check_links,
        workspace,
        "--include-templates",
        "--include-ignored",
        "--graph",
        adopt / "links-before.json",
    )
    if result.code == 2:
        raise AssertionError(result.errors)


def _make_move_list(
    rows: list[tuple[str, str]],
    *,
    backup: str = "backup-copy",
    approved: str = "no",
    finished: str | None = None,
    rewritten: list[str] | None = None,
    protected: list[str] | None = None,
) -> str:
    """Build a move-list.md string for tests."""
    header = ["---"]
    if backup is not None:
        header.append(f"backup: {backup}" if backup else "backup:")
    if approved is not None:
        header.append(f"approved: {approved}")
    if finished is not None:
        header.append(f"finished: {finished}")
    header.append("---")
    lines = [*header, "", "# Move list", "", "## Moves", "", "| From | To |", "|---|---|"]
    for src, dst in rows:
        lines.append(f"| {src} | {dst} |")
    if rewritten is not None:
        lines.extend(["", "## Rewritten", ""])
        for item in rewritten:
            lines.append(f"- `{item}`: rewritten.")
    lines.extend(["", "## Name clashes", "", "None.", "", "## Protected files", ""])
    if protected:
        for item in protected:
            lines.append(f"- {item}")
    else:
        lines.append("None.")
    lines.extend(["", "## How to go back", "", "1. Restore backup.", ""])
    return "\n".join(lines)


class MoveListRules(CheckTest):
    """Rule move-list (FSD-006.16, .17, .18, .21)."""

    def test_a_good_move_list_passes(self) -> None:
        """FSD-006.16: valid unapproved move list passes."""
        write_files(
            self.folder,
            {
                "readme.md": "# Top\n\n- [Bakery](notes/bakery.md)\n- [Cafe](notes/cafe.md)\n",
                "notes/bakery.md": "Bakery.\n",
                "notes/cafe.md": "Cafe.\n",
                "final v2.docx": "docx-bytes",
                "receipts/a.pdf": "pdf",
            },
        )
        _record_links(self.folder)
        write_files(self.folder, {"_adopt/move-list.md": MOVE_LIST_EXAMPLE})
        result = self.run_check("--json")
        self.assertEqual(result.code, 0, result.output + result.errors)
        data = json.loads(result.output)
        self.assertEqual(data["findings"], [])
        self.assertIn(
            "nothing on the move list has moved yet, so only the rules"
            " move-list and collision ran",
            data["notices"],
        )

    def test_before_the_moves_only_the_rules_about_moving_run(self) -> None:
        """FSD-006.21: only move-list and collision run before moves."""
        write_files(
            self.folder,
            {
                "readme.md": "Fill in: open gap.\n",
                "notes/Voice.md": "A.\n",
                "notes/voice.md": "B.\n",
                "flow/01-draft/BRIEF.md": "# Bad brief\n",
            },
        )
        has_case_clash = len(list((self.folder / "notes").iterdir())) == 2
        _record_links(self.folder)
        write_files(
            self.folder,
            {"_adopt/move-list.md": _make_move_list([("`readme.md`", "`AGENTS.md`")])},
        )
        result = self.run_check("--json")
        data = json.loads(result.output)
        rules = {item["rule"] for item in data["findings"]}
        expected_rules = {"collision"} if has_case_clash else set()
        self.assertEqual(rules, expected_rules)
        self.assertIn(
            "nothing on the move list has moved yet, so only the rules"
            " move-list and collision ran",
            data["notices"],
        )

    def test_each_broken_move_list_fails(self) -> None:
        """FSD-006.16: each pre-move violation reports a finding."""
        # No backup, and an unclear approval. Capitals count here.
        write_files(self.folder, {"a.md": "A.\n"})
        _record_links(self.folder)
        write_files(
            self.folder,
            {
                "_adopt/move-list.md": (
                    "---\nBackup: copy\nApproved: no\nFinished: 2027-01-04\n---\n\n"
                    "## Moves\n\n| From | To |\n|---|---|\n| `a.md` | `b.md` |\n"
                )
            },
        )
        result = self.run_check()
        self.assertEqual(result.code, 1)
        self.assertIn(
            "_adopt/move-list.md: no backup is named. Stop here until `backup:` says where it is.",
            result.output,
        )
        self.assertIn(
            "_adopt/move-list.md: it isn't clear whether this list is approved."
            " Write `approved: no`, or `approved: yes, ` and the date.",
            result.output,
        )

        # Empty backup and invalid finished value.
        write_files(
            self.folder,
            {
                "_adopt/move-list.md": _make_move_list(
                    [("`a.md`", "`b.md`")],
                    backup="",
                    approved="yes, 2027-99-99",
                    finished="soon",
                )
            },
        )
        result = self.run_check()
        self.assertIn("no backup is named", result.output)
        self.assertIn("it isn't clear whether this list is approved", result.output)
        self.assertIn("the value of `finished` isn't a date", result.output)

        # Rule 2: source missing from links-before.json.
        write_files(
            self.folder,
            {
                "_adopt/move-list.md": _make_move_list(
                    [("`notes/x.md`", "`clients/x.md`")],
                )
            },
        )
        result = self.run_check()
        self.assertIn("`notes/x.md` wasn't there when the links were recorded.", result.output)

        # Rule 3: media and editing project folder.
        write_files(
            self.folder,
            {
                "photo.JPG": "img",
                "film/Film.fcpbundle/info.plist": "xml",
                "film/notes.txt": "txt",
            },
        )
        _record_links(self.folder)
        write_files(
            self.folder,
            {
                "_adopt/move-list.md": _make_move_list(
                    [
                        ("`photo.JPG`", "`pics/photo.JPG`"),
                        ("`film/notes.txt`", "`docs/notes.txt`"),
                        ("`film/`", "`movies/`"),
                    ]
                )
            },
        )
        result = self.run_check()
        self.assertIn(
            "`photo.JPG` is protected: it's media. It has to stay where it is.",
            result.output,
        )
        self.assertIn(
            "`film/notes.txt` is protected: it belongs to an editing project."
            " It has to stay where it is.",
            result.output,
        )
        self.assertIn(
            "`film/Film.fcpbundle/info.plist` is protected: it belongs to an editing project.",
            result.output,
        )

        # Rule 4: wikilinks prevent rename, allow move under same name.
        write_files(
            self.folder,
            {
                "readme.md": "See [[BAKERY]], [[notes/cafe|Cafe]], [[pie#top]].\n",
                "notes/bakery.md": "B.\n",
                "notes/cafe.md": "C.\n",
                "notes/pie.md": "P.\n",
            },
        )
        _record_links(self.folder)
        write_files(
            self.folder,
            {
                "_adopt/move-list.md": _make_move_list(
                    [
                        ("`notes/bakery.md`", "`clients/bread.md`"),
                        ("`notes/cafe.md`", "`clients/cafe.md`"),
                        ("`notes/pie.md`", "`clients/cake.md`"),
                    ]
                )
            },
        )
        result = self.run_check()
        self.assertIn(
            "`notes/bakery.md` can't get a new name: readme.md finds it with [[BAKERY]].",
            result.output,
        )
        self.assertIn(
            "`notes/pie.md` can't get a new name: readme.md finds it with [[pie#top]].",
            result.output,
        )
        self.assertNotIn("`notes/cafe.md` can't get a new name", result.output)

        # Rule 5: collision including staying file and case-folding.
        write_files(
            self.folder,
            {
                "readme.md": "R.\n",
                "notes/bakery.md": "B.\n",
                "clients/Bakery.md": "Old.\n",
            },
        )
        _record_links(self.folder)
        write_files(
            self.folder,
            {
                "_adopt/move-list.md": _make_move_list(
                    [
                        ("`readme.md`", "`clients/bakery.md`"),
                        ("`notes/bakery.md`", "`clients/bakery.md`"),
                    ]
                )
            },
        )
        result = self.run_check()
        self.assertIn("would both end up as `clients/bakery.md`.", result.output)

        # Rule 6, and rows that contradict themselves or each other.
        write_files(self.folder, {"a.md": "A.\n", "b.md": "B.\n", "dir/c.md": "C.\n"})
        _record_links(self.folder)
        write_files(
            self.folder,
            {
                "_adopt/move-list.md": _make_move_list(
                    [
                        ("`a.md`", "`CON/note.md`"),
                        ("`b.md`", "`.git/x.md`"),
                        ("`b.md`", "`_adopt/x.md`"),
                        ("`dir/`", "`file.md`"),
                    ]
                )
            },
        )
        result = self.run_check()
        self.assertIn("won't work on Windows (CON)", result.output)
        self.assertIn("is inside `.git`", result.output)
        self.assertIn('appears more than once in "Moves"', result.output)
        self.assertIn(
            "one of these is a folder and the other isn't. A folder ends with a slash.",
            result.output,
        )

        # Rule 6: _adopt destination.
        write_files(
            self.folder,
            {"_adopt/move-list.md": _make_move_list([("`b.md`", "`_adopt/x.md`")])},
        )
        self.assertIn("is inside `_adopt/`", self.run_check().output)

        # Rule 7: moved before approval.
        (self.folder / "a.md").rename(self.folder / "moved-a.md")
        write_files(
            self.folder,
            {
                "AGENTS.md": "# Top\n\n- [B](b.md)\n",
                "_adopt/move-list.md": _make_move_list([("`a.md`", "`moved-a.md`")]),
            },
        )
        result = self.run_check()
        self.assertIn("`a.md` has moved, but the list isn't approved.", result.output)

    def test_kinds_a_preset_adds_are_protected(self) -> None:
        """FSD-006.16: Both lists of protected files count."""
        write_files(
            self.folder,
            {
                "AGENTS.md": "# Top\n\n## Protected files\n\n- `.PDF`: signed.\n",
                "receipts/tax.txt": "tax",
                "contract.PDF": "pdf",
                "keep.txt": "keep",
            },
        )
        _record_links(self.folder)
        write_files(
            self.folder,
            {
                "_adopt/move-list.md": _make_move_list(
                    [
                        ("`receipts/`", "`archive/`"),
                        ("`contract.PDF`", "`docs/contract.PDF`"),
                        ("`keep.txt`", "`docs/keep.txt`"),
                    ],
                    protected=["`receipts/`: bookkeeper.", "`keep.txt`: stay."],
                )
            },
        )
        result = self.run_check()
        self.assertEqual(result.code, 1)
        for name in ("receipts/tax.txt", "contract.PDF", "keep.txt"):
            expected = (
                f"`{name}` is protected: it's on the list of protected files."
                " It has to stay where it is."
            )
            self.assertIn(expected, result.output)

    def test_moved_links_lead_to_the_same_item(self) -> None:
        """FSD-006.17: valid post-move workspace and links pass."""
        write_files(
            self.folder,
            {
                "readme.md": (
                    "# Directory\n\nThis directory lists old notes.\n\n"
                    "- [Bakery](notes/bakery.md)\n- [Cafe](notes/cafe.md)\n"
                    "- [Notes](notes/)\n"
                ),
                "notes/bakery.md": "Bakery.\n",
                "notes/cafe.md": "Cafe.\n",
                "kit/offer.docx": "hello",
                "kit/templates/t.md": "- [Bakery](../../notes/bakery.md)\n",
            },
        )
        _record_links(self.folder)
        (self.folder / "clients").mkdir()
        (self.folder / "notes/bakery.md").rename(self.folder / "clients/bakery.md")
        (self.folder / "notes/cafe.md").rename(self.folder / "clients/cafe.md")
        (self.folder / "notes").rmdir()
        write_files(
            self.folder,
            {
                "AGENTS.md": "# Top\n\n- [Clients](clients/)\n",
                "readme.md": (
                    "# Directory\n\nThis directory lists old notes.\n\n"
                    "- [Bakery](clients/bakery.md)\n- [Cafe](clients/cafe.md)\n"
                    "- [Clients](clients/)\n"
                ),
                "kit/templates/t.md": "- [Bakery](../../clients/bakery.md)\n",
                "_adopt/move-list.md": _make_move_list(
                    [("`notes/`", "`clients/`")],
                    approved="yes, 2027-01-04",
                ),
            },
        )
        result = self.run_check("--json")
        self.assertEqual(result.code, 0, result.output + result.errors)

    def test_swapped_links_fail(self) -> None:
        """FSD-006.17: swapped, broken, and count-changed links fail."""
        write_files(
            self.folder,
            {
                "readme.md": "# Top\n\n- [B](notes/bakery.md) [C](notes/cafe.md)\n",
                "other.md": "- [B](notes/bakery.md) [C](notes/cafe.md) [D](notes/bakery.md)\n",
                "gone_link.md": "- [B](notes/bakery.md)\n",
                "notes/bakery.md": "Bakery.\n",
                "notes/cafe.md": "Cafe.\n",
            },
        )
        _record_links(self.folder)
        (self.folder / "clients").mkdir()
        (self.folder / "notes/bakery.md").rename(self.folder / "clients/bakery.md")
        (self.folder / "notes/cafe.md").rename(self.folder / "clients/cafe.md")
        (self.folder / "notes").rmdir()
        write_files(
            self.folder,
            {
                "AGENTS.md": "# Top\n\n- [Clients](clients/)\n",
                "readme.md": "# Top\n\n- [B](clients/cafe.md) [C](clients/bakery.md)\n",
                "other.md": "- [B](clients/bakery.md) [C](clients/cafe.md)\n",
                "gone_link.md": "- [B](clients/missing.md)\n",
                "_adopt/move-list.md": _make_move_list(
                    [("`notes/`", "`clients/`")],
                    approved="yes, 2027-01-04",
                ),
            },
        )
        result = self.run_check()
        self.assertEqual(result.code, 1)
        self.assertIn(
            "readme.md:3: this link led to notes/bakery.md,"
            " so it should lead to clients/bakery.md now. It leads to clients/cafe.md.",
            result.output,
        )
        self.assertIn(
            "other.md: this file had 3 links before the moves, and now it has 2."
            " Compare it with the backup.",
            result.output,
        )
        self.assertIn(
            "gone_link.md:1: this link led to notes/bakery.md,"
            " so it should lead to clients/bakery.md now. It leads nowhere.",
            result.output,
        )

    def test_a_lost_file_fails(self) -> None:
        """FSD-006.17: lost file and changed non-Markdown size fail."""
        write_files(
            self.folder,
            {
                "AGENTS.md": "# Top\n\n- [Kit](kit/)\n",
                "kit/offer.docx": "x" * 4_096,
                "receipts/a.pdf": "pdf",
                "copied.md": "copied\n",
            },
        )
        _record_links(self.folder)
        (self.folder / "receipts/a.pdf").unlink()
        (self.folder / "kit/offer.docx").write_text("y" * 4_000, encoding="utf-8")
        write_files(self.folder, {"copied-new.md": "copied\n"})
        write_files(
            self.folder,
            {
                "_adopt/move-list.md": _make_move_list(
                    [("`copied.md`", "`copied-new.md`")],
                    approved="yes, 2027-01-04",
                )
            },
        )
        result = self.run_check()
        self.assertEqual(result.code, 1)
        self.assertIn(
            "receipts/a.pdf: this file is gone: it isn't at its old place or at its new one.",
            result.output,
        )
        self.assertIn(
            "kit/offer.docx: this file was 4,096 bytes before the moves,"
            " and now it's 4,000. Compare it with the backup.",
            result.output,
        )
        self.assertNotIn("copied.md: this file is gone", result.output)

    def test_a_finished_move_list_is_left_alone(self) -> None:
        """FSD-006.18: A finished list is history."""
        write_files(
            self.folder,
            {
                "AGENTS.md": "# Top\n\n- [Note](note.md)\n",
                "note.md": "Fill in: gap.\n",
                "_adopt/move-list.md": "---\nfinished: 2027-01-04\n---\n\nBroken.\n",
            },
        )
        result = self.run_check("--json")
        self.assertEqual(result.code, 1)
        rules = {item["rule"] for item in json.loads(result.output)["findings"]}
        self.assertEqual(rules, {"gap"})

    def test_missing_and_hand_recorded_links_before(self) -> None:
        """FSD-006.16: Something has to say what there was."""
        write_files(
            self.folder,
            {
                "a.md": "A.\n",
                "_adopt/move-list.md": _make_move_list([("`a.md`", "`b.md`")]),
            },
        )
        result = self.run_check()
        self.assertEqual(result.code, 1)
        self.assertIn(
            "_adopt/links-before.json: nothing says which files and links there were."
            " Make it with check_links.py and --graph.",
            result.output,
        )
        write_files(self.folder, {"_adopt/links-before.md": "# By hand\n"})
        hand = self.run_check("--json")
        self.assertEqual(hand.code, 0, hand.output)
        self.assertIn(
            "the links weren't compared, because they were recorded by hand",
            json.loads(hand.output)["notices"],
        )

    def test_missing_moves_section_and_empty_moves_table(self) -> None:
        """FSD-006.16: missing Moves fails; empty Moves table passes."""
        write_files(self.folder, {"a.md": "A.\n"})
        _record_links(self.folder)
        write_files(
            self.folder,
            {"_adopt/move-list.md": "---\nbackup: copy\napproved: no\n---\n\n# Move list\n"},
        )
        result = self.run_check()
        self.assertEqual(result.code, 1)
        self.assertIn(
            '_adopt/move-list.md: nothing says what moves. Add a "Moves" section with a table.',
            result.output,
        )
        write_files(self.folder, {"_adopt/move-list.md": _make_move_list([])})
        self.assertEqual(self.run_check().code, 0)

    def test_unsafe_json_and_shortcut_are_never_opened(self) -> None:
        """FSD-006.16: unsafe paths in JSON and list report findings."""
        with tempfile.TemporaryDirectory() as outside:
            secret = Path(outside) / "secret.md"
            secret.write_text("secret\n", encoding="utf-8")
            write_files(self.folder, {"a.md": "A.\n"})
            make_shortcut(self.folder / "link.md", secret)
            bad_json = {
                "tool": "check_links",
                "format": 1,
                "files": [
                    {"path": "/etc/passwd", "bytes": 1},
                    {"path": "../secret.md", "bytes": 1},
                    {"path": "link.md", "bytes": 1},
                    {"path": "a.md", "bytes": "bad"},
                ],
                "links": ["not-an-object"],
            }
            write_files(
                self.folder,
                {
                    "_adopt/links-before.json": json.dumps(bad_json),
                    "_adopt/move-list.md": _make_move_list(
                        [
                            ("`/etc/passwd`", "`x.md`"),
                            ("`../secret.md`", "`y.md`"),
                            ("`link.md`", "`z.md`"),
                        ]
                    ),
                },
            )
            result = self.run_check()
            self.assertEqual(result.code, 1)
            self.assertIn("absolute", result.output)
            self.assertIn("`..`", result.output)
            self.assertIn("shortcut", result.output)
            self.assertIn("invalid size", result.output)
            self.assertIn("isn't an object", result.output)

    def test_swap_folder_into_self_and_special_names(self) -> None:
        """FSD-006.16: Odd but valid lists pass."""
        write_files(
            self.folder,
            {
                "a.md": "A.\n",
                "b.md": "B.\n",
                "notes/n.md": "N.\n",
                "odd`name.txt": "O.\n",
                "a|b.txt": "P.\n",
                "日本語 space.md": "J.\n",
            },
        )
        _record_links(self.folder)
        move_list = _make_move_list(
            [
                ("`a.md`", "`b.md`"),
                ("`b.md`", "`a.md`"),
                ("`notes/`", "`notes/old/`"),
                ("``odd`name.txt``", "`odd-name.txt`"),
                ("`a\\|b.txt`", "`ab.txt`"),
                ("`日本語 space.md`", "`moved space.md`"),
            ]
        ).replace("\n", "\r\n")
        (self.folder / "_adopt/move-list.md").write_bytes(move_list.encode("utf-8"))
        result = self.run_check()
        self.assertEqual(result.code, 0, result.output + result.errors)

    def test_five_thousand_files_are_fast(self) -> None:
        """FSD-006.16: 5,000 files in JSON run well under 30 seconds."""
        notes = self.folder / "notes"
        notes.mkdir()
        files = []
        for i in range(5_000):
            name = f"f{i:04d}.md"
            (notes / name).write_text("x\n", encoding="utf-8")
            files.append({"path": f"notes/{name}", "bytes": 2})
        graph = {"tool": "check_links", "format": 1, "files": files, "links": []}
        write_files(
            self.folder,
            {
                "_adopt/links-before.json": json.dumps(graph),
                "_adopt/move-list.md": _make_move_list([("`notes/`", "`clients/`")]),
            },
        )
        start = time.process_time()
        result = self.run_check()
        elapsed = time.process_time() - start
        self.assertEqual(result.code, 0, result.output + result.errors)
        self.assertLess(elapsed, 10.0)

    def test_post_move_edge_cases(self) -> None:
        """FSD-006.17: Fine links give no finding."""
        write_files(
            self.folder,
            {
                "readme.md": (
                    "# Old\n\n- [Copied](notes/a.md)\n- [Folder](notes/)\n- [Broken](missing.md)\n"
                ),
                "rewrite.md": "- [Old](notes/a.md)\n",
                "notes/a.md": "A.\n",
            },
        )
        _record_links(self.folder)
        (self.folder / "clients").mkdir()
        (self.folder / "clients/a.md").write_text("A.\n", encoding="utf-8")
        (self.folder / "notes/a.md").unlink()
        (self.folder / "notes").rmdir()
        write_files(
            self.folder,
            {
                "AGENTS.md": "# Top\n\n- [Clients](clients/)\n",
                "notes/a.md": "A.\n",
                "readme.md": (
                    "# Directory\n\nDetails about this folder.\n\n"
                    "- [Copied](notes/a.md)\n- [Folder](missing-dir/)\n"
                    "- [Broken](still-missing.md)\n"
                ),
                "rewrite.md": "- [Changed](clients/a.md)\n- [Extra](clients/a.md)\n",
                "_adopt/move-list.md": _make_move_list(
                    [("`notes/a.md`", "`clients/a.md`")],
                    approved="yes, 2027-01-04",
                    rewritten=["rewrite.md"],
                ),
            },
        )
        # Remove notes/ for the "folder without a row is gone" case.
        (self.folder / "notes/a.md").unlink()
        (self.folder / "notes").rmdir()
        write_files(
            self.folder,
            {
                "readme.md": (
                    "# Directory\n\nDetails about this folder.\n\n"
                    "- [Copied](clients/a.md)\n- [Folder](missing-dir/)\n"
                    "- [Broken](still-missing.md)\n"
                ),
            },
        )
        result = self.run_check("--json")
        self.assertEqual(result.code, 0, result.output + result.errors)

    def test_copied_target_accepts_old_and_new_link(self) -> None:
        """FSD-006.17: target at both places accepts old or new link."""
        write_files(
            self.folder,
            {
                "old_link.md": "- [A](notes/a.md)\n",
                "new_link.md": "- [A](notes/a.md)\n",
                "notes/a.md": "A.\n",
            },
        )
        _record_links(self.folder)
        write_files(
            self.folder,
            {
                "AGENTS.md": "# Top\n\n- [Clients](clients/)\n",
                "clients/a.md": "A.\n",
                "new_link.md": "- [A](clients/a.md)\n",
                "_adopt/move-list.md": _make_move_list(
                    [("`notes/a.md`", "`clients/a.md`")],
                    approved="yes, 2027-01-04",
                ),
            },
        )
        result = self.run_check("--json")
        self.assertEqual(result.code, 0, result.output + result.errors)

    def test_bad_json_and_unreadable_move_list_never_crash(self) -> None:
        """FSD-006.16: Bad files give a message."""
        write_files(
            self.folder,
            {
                "a.md": "A.\n",
                "_adopt/links-before.json": "{not json",
                "_adopt/move-list.md": _make_move_list([("`a.md`", "`b.md`")]),
            },
        )
        bad_json = self.run_check()
        self.assertEqual(bad_json.code, 1)
        self.assertIn("Make it with check_links.py and --graph.", bad_json.output)

        (self.folder / "_adopt/move-list.md").write_bytes(b"\xff\xfe\x00")
        unreadable = self.run_check("--json")
        self.assertEqual(unreadable.code, 1)
        rules = {item["rule"] for item in json.loads(unreadable.output)["findings"]}
        self.assertIn("read", rules)

    def test_wikilink_in_code_is_ignored_and_variants_match(self) -> None:
        """FSD-006.16: Links by name are found."""
        write_files(
            self.folder,
            {
                "readme.md": (
                    "Ignore `[[safe]]`.\n"
                    "```\n[[also_safe]]\n```\n"
                    "Match [[alpha.md]] and [[notes/beta]].\n"
                ),
                "safe.md": "S.\n",
                "also_safe.md": "A.\n",
                "alpha.md": "Alpha.\n",
                "notes/beta.md": "Beta.\n",
            },
        )
        _record_links(self.folder)
        write_files(
            self.folder,
            {
                "_adopt/move-list.md": _make_move_list(
                    [
                        ("`safe.md`", "`safe2.md`"),
                        ("`also_safe.md`", "`also_safe2.md`"),
                        ("`alpha.md`", "`alpha2.md`"),
                        ("`notes/beta.md`", "`clients/beta2.md`"),
                    ]
                )
            },
        )
        result = self.run_check()
        self.assertEqual(result.code, 1)
        self.assertNotIn("`safe.md`", result.output)
        self.assertNotIn("`also_safe.md`", result.output)
        self.assertIn(
            "`alpha.md` can't get a new name: readme.md finds it with [[alpha.md]].",
            result.output,
        )
        self.assertIn(
            "`notes/beta.md` can't get a new name: readme.md finds it with [[notes/beta]].",
            result.output,
        )


if __name__ == "__main__":
    unittest.main()


class MoveListSafety(CheckTest):
    """Cases in which a file could get lost, or moved by mistake."""

    def adopt(self, files: dict[str, str], *rows: tuple[str, str], **parts: object) -> None:
        """Record the files that are there, and write a move list."""
        write_files(self.folder, files)
        _record_links(self.folder)
        table = [(f"`{old}`", f"`{new}`") for old, new in rows]
        write_files(self.folder, {"_adopt/move-list.md": _make_move_list(table, **parts)})

    def test_a_lost_file_is_seen_behind_the_one_that_replaced_it(self) -> None:
        """FSD-006.17, R1.11: Another file at the old place isn't it."""
        rows = (("a.md", "b.md"), ("b.md", "c.md"))
        self.adopt({"a.md": "A\n", "b.md": "B\n"}, *rows, approved="yes, 2027-01-04")
        (self.folder / "a.md").replace(self.folder / "b.md")
        result = self.run_check()
        self.assertIn("b.md: this file is gone", result.output)
        self.assertNotIn("a.md: this file is gone", result.output)

    def test_links_follow_files_that_swap_their_names(self) -> None:
        """FSD-006.17, R1.11: The old place may hold another file."""
        page = "[A](a.md)\n"
        rows = (("a.md", "b.md"), ("b.md", "a.md"))
        files = {"page.md": page, "a.md": "A\n", "b.md": "B\n"}
        self.adopt(files, *rows, ("page.md", "p.md"), approved="yes, 2027-01-04")
        (self.folder / "page.md").unlink()
        write_files(self.folder, {"p.md": page, "a.md": "B\n", "b.md": "A\n"})
        expected = (
            "p.md:1: this link led to a.md, so it should lead to b.md now. It leads to a.md."
        )
        self.assertIn(expected, self.run_check().output)

    def test_links_follow_folders_that_take_another_ones_name(self) -> None:
        """FSD-006.17, R1.11: The same goes for folders."""
        files = {"page.md": "[N](notes/)\n", "notes/a.md": "A\n", "clients/b.md": "B\n"}
        rows = (("notes/", "archive/"), ("clients/", "notes/"))
        self.adopt(files, *rows, approved="yes, 2027-01-04")
        (self.folder / "notes").rename(self.folder / "archive")
        (self.folder / "clients").rename(self.folder / "notes")
        self.assertIn("so it should lead to archive now", self.run_check().output)

    def test_a_file_that_nobody_recorded_is_protected_too(self) -> None:
        """FSD-006.16, R10.04: What git ignores still counts."""
        self.adopt({"notes/a.md": "A\n"}, ("notes/", "clients/"))
        write_files(self.folder, {"notes/tour.mp4": "film"})
        self.assertIn("`notes/tour.mp4` is protected: it's media.", self.run_check().output)

    def test_protected_lines_are_read_generously(self) -> None:
        """FSD-006.16, R10.04: A small slip doesn't unprotect files."""
        for entry in ("`receipts`", "`receipts/`", "`*.PDF`", "`.pdf`"):
            with self.subTest(entry):
                files = {"receipts/a.pdf": "x"}
                self.adopt(files, ("receipts/", "kit/"), protected=[f"{entry}: kept."])
                expected = "`receipts/a.pdf` is protected: it's on the list of protected files."
                self.assertIn(expected, self.run_check().output)

    def test_a_protected_line_that_says_nothing_is_named(self) -> None:
        """FSD-006.16, R10.04: Nobody thinks a file is safe if not."""
        for entry in ("receipts/: the bookkeeper's.", "`clients/*/photos/`: photos."):
            with self.subTest(entry):
                self.adopt({"a.md": "A\n"}, ("a.md", "b.md"), protected=[entry])
                result = self.run_check()
                self.assertEqual(result.code, 1)
                self.assertIn("this line protects nothing yet.", result.output)

    def test_rows_below_an_empty_line_count(self) -> None:
        """FSD-006.16, R10.04: No row goes unchecked."""
        self.adopt({"a.md": "A\n", "b.jpg": "b"}, ("a.md", "c.md"))
        page = self.folder / "_adopt/move-list.md"
        text = page.read_text(encoding="utf-8")
        text = text.replace("`c.md` |\n", "`c.md` |\n\n| `b.jpg` | `d.jpg` |\n")
        page.write_text(text, encoding="utf-8", newline="\n")
        self.assertIn("`b.jpg` is protected: it's media.", self.run_check().output)

    def test_an_empty_folder_is_no_move(self) -> None:
        """FSD-006.21: The new place may be there already."""
        self.adopt({"notes/a.md": "A\n"}, ("notes/", "clients/"))
        (self.folder / "clients").mkdir()
        result = self.run_check()
        self.assertEqual(result.code, 0, result.output)
        self.assertIn("nothing on the move list has moved yet", result.output)

    def test_only_the_capitals_can_change(self) -> None:
        """FSD-006.16: On some systems both names open the same file."""
        self.adopt({"readme.md": "A\n"}, ("readme.md", "README.md"))
        result = self.run_check()
        self.assertEqual(result.code, 0, result.output)
        (self.folder / "readme.md").rename(self.folder / "README.md")
        self.assertIn("`readme.md` has moved, but", self.run_check().output)

    def test_a_move_list_that_git_ignores_is_checked(self) -> None:
        """FSD-006.16: A private folder isn't a way around the rules."""
        with git_repository() as folder:
            self.folder = folder
            self.adopt({"a.jpg": "A", ".gitignore": "_adopt/\n"}, ("a.jpg", "b.jpg"))
            self.assertIn("`a.jpg` is protected: it's media.", self.run_check().output)

    def test_a_row_that_nobody_can_follow_is_named(self) -> None:
        """FSD-006.16: No row is left out in silence."""
        cases = {
            "| `a.md` |": "this row of the Moves table is broken.",
            "| a.md | `b.md` |": "paths in the Moves table have to stand in `code`.",
            "| `a.md` | b.md |": "paths in the Moves table have to stand in `code`.",
            "| `a.md` twice | `b.md` |": "paths in the Moves table have to stand in `code`.",
            "| `../a.md` | `b.md` |": "`../a.md`: ",
            "| `a.md` | `../b.md` |": "`../b.md`: ",
            "| `/a.md` | `b.md` |": "`/a.md`: ",
            "| `a.md` | `notes\\b.md` |": "`notes\\b.md`: ",
            "| `./` | `b/` |": "`./`: ",
        }
        for row, expected in cases.items():
            with self.subTest(row):
                self.adopt({"a.md": "A\n"}, ("OLD", "NEW"))
                page = self.folder / "_adopt/move-list.md"
                text = page.read_text(encoding="utf-8").replace("| `OLD` | `NEW` |", row)
                page.write_text(text, encoding="utf-8", newline="\n")
                result = self.run_check()
                self.assertEqual(result.code, 1)
                self.assertIn(f"_adopt/move-list.md:12: {expected}", result.output)

    def test_a_broken_record_is_named(self) -> None:
        """FSD-006.17, R1.11: A record with a hole can't prove much."""
        file = {"path": "a.md", "bytes": 2}
        link = {"from": "a.md", "line": 1, "target": "b.md", "leads_to": "b.md", "state": "ok"}
        cases = [
            ({"files": ["a.md"]}, "an entry that isn't an object"),
            ({"files": [{"bytes": 2}]}, "missing its path"),
            ({"files": [{"path": "../a.md", "bytes": 2}]}, "`../a.md`: "),
            ({"files": [{"path": "a.md", "bytes": -1}]}, "`a.md` has an invalid size."),
            ({"files": [{"path": "a.md", "bytes": True}]}, "`a.md` has an invalid size."),
            ({"links": ["a.md"]}, "an entry that isn't an object"),
            ({"links": [link | {"line": 0}]}, "missing fields or has the wrong form"),
            ({"links": [link | {"leads_to": 5}]}, "missing fields or has the wrong form"),
            ({"links": [link | {"section": 5}]}, "missing fields or has the wrong form"),
            ({"links": [link | {"from": "../a.md"}]}, "`../a.md`: "),
            ({"links": [link | {"leads_to": "../b.md"}]}, "`../b.md`: "),
            ({"links": [link | {"leads_to": None}]}, "a working link has no target path"),
            ({"files": None}, "nothing says which files and links there were."),
            ({"links": None}, "nothing says which files and links there were."),
            ({"tool": "other"}, "nothing says which files and links there were."),
            ({"format": 2}, "nothing says which files and links there were."),
        ]
        self.adopt({"a.md": "A\n"}, ("a.md", "b.md"))
        for change, expected in cases:
            with self.subTest(change):
                record = {"tool": "check_links", "format": 1, "files": [file], "links": []}
                text = json.dumps(record | change)
                write_files(self.folder, {"_adopt/links-before.json": text})
                result = self.run_check()
                self.assertEqual(result.code, 1)
                self.assertIn("_adopt/links-before.json: ", result.output)
                self.assertIn(expected, result.output)

    def test_everything_around_an_editing_project_stays(self) -> None:
        """FSD-006.16, R10.04: Nobody can see what a project uses."""
        files = {"film/cut.prproj": "p", "film/notes/plan.md": "P\n", "a.md": "A\n"}
        for row in (("film/notes/plan.md", "plan.md"), ("film/", "old/"), ("film/notes/", "n/")):
            with self.subTest(row):
                self.adopt(files, row)
                result = self.run_check()
                self.assertEqual(result.code, 1)
                self.assertIn("is protected: ", result.output)
        self.adopt(files, ("a.md", "b.md"))
        result = self.run_check()
        self.assertEqual(result.code, 0, result.output)

    def test_some_projects_are_folders(self) -> None:
        """FSD-006.16, R10.04: On a Mac, a project can be a folder."""
        self.adopt({"film/cut.fcpbundle/data.txt": "d", "film/a.md": "A\n"}, ("film/a.md", "a.md"))
        self.assertIn("`film/a.md` is protected: ", self.run_check().output)

    def test_a_protected_folder_goes_nowhere_even_if_it_is_empty(self) -> None:
        """FSD-006.16, R10.04: An empty folder counts too."""
        self.adopt({"a.md": "A\n"}, ("receipts/", "kit/"), protected=["`receipts/`: kept."])
        (self.folder / "receipts").mkdir()
        self.assertIn("`receipts/` is protected: ", self.run_check().output)

    def test_a_link_through_a_shortcut_stays_a_fine_link(self) -> None:
        """FSD-006.17: A shortcut inside the workspace does no harm."""
        write_files(self.folder, {"notes/b.md": "B\n"})
        make_shortcut(self.folder / "short.md", self.folder / "notes/b.md")
        self.adopt({"page.md": "[B](short.md)\n", "a.md": "A\n"}, ("a.md", "c.md"))
        result = self.run_check()
        self.assertEqual(result.code, 0, result.output)

    def test_an_unreadable_list_stops_the_check(self) -> None:
        """FSD-006.16: A list that can't be read has not passed."""
        self.adopt({"a.md": "A\n"}, ("a.md", "b.md"))
        page = self.folder / "_adopt/move-list.md"
        page.write_bytes(b"\xff\xfe\x00")
        result = self.run_check()
        self.assertEqual(result.code, 1)
        self.assertIn("_adopt/move-list.md: ", result.output)
        page.unlink()
        page.mkdir()
        result = self.run_check()
        self.assertEqual(result.code, 1)
        self.assertIn("this isn't an ordinary file, so it wasn't opened.", result.output)

    def test_an_ending_can_be_long_or_a_whole_name(self) -> None:
        """FSD-006.16, R10.04: `.tar.gz` and `.env` are endings too."""
        for name, entry in (("old.TAR.GZ", ".tar.gz"), (".env", ".env")):
            with self.subTest(entry):
                row = (f"keep/{name}", f"kit/{name}")
                self.adopt({row[0]: "x"}, row, protected=[f"`{entry}`: kept."])
                self.assertIn(f"`{row[0]}` is protected: ", self.run_check().output)
