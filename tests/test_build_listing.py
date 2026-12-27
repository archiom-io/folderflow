"""Tests for the listing generator (FSD-004)."""

import json
import re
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
    write_files,
)

build_listing = load_script("skills/folderflow/scripts/build_listing.py")
check_links = load_script("skills/folderflow/scripts/check_links.py")
common = load_script("skills/folderflow/scripts/_common.py")

CLIENTS = {
    "clients/lakeside-bakery.md": (
        "---\nstage: draft sent\nnext: 2027-01-12\n---\n\n# Lakeside Bakery\n"
    ),
    "clients/hill-cafe.md": "---\nstage: found\nnext: 2027-01-05\n---\n\n# Hill Café\n",
    "clients/山田工務店.md": "---\nstage: waiting\n---\n",
}
SHOWN = ("--collection", "clients", "--fields", "stage,next", "--sort", "next")
LISTING = "clients/_listing.md"
UP_TO_DATE = "0 findings. Checked 1 listing, 3 notes.\n"
OUT_OF_DATE = f"{LISTING}: this listing is out of date. Run build_listing.py."


class ListingTest(unittest.TestCase):
    """A test with a small workspace of its own."""

    def setUp(self) -> None:
        """Make an empty folder."""
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name).resolve()

    def build(self, *arguments: str) -> Result:
        """Run the tool on the folder."""
        return run_main(build_listing, self.folder, *arguments)

    def make(self, files: dict[str, str], *arguments: str) -> Result:
        """Write some files, and make a listing of them."""
        write_files(self.folder, files)
        return self.build(*(arguments or SHOWN))

    def read(self, place: str = LISTING) -> str:
        """Return the text of a listing."""
        return (self.folder / place).read_text(encoding="utf-8")

    def read_titles(self, place: str = LISTING) -> list[str]:
        """Return the titles in a listing, in their order."""
        return re.findall(r"^\| \[(.*?)\]\(", self.read(place), re.MULTILINE)

    def find(self, result: Result) -> list[str]:
        """Return the lines with findings, and expect some."""
        self.assertEqual((result.code, result.errors), (1, ""))
        return result.output.partition("\n\n")[0].splitlines()

    def assert_untouched(self, text: str, *arguments: str) -> list[str]:
        """Expect findings and the same listing, and return them."""
        found = self.find(self.build(*arguments))
        self.assertEqual(self.read(), text)
        return found


class Making(ListingTest):
    """What a listing shows."""

    def test_a_listing_shows_the_chosen_fields(self) -> None:
        """FSD-004.1, R4.01, R4.04: Exactly the format's example."""
        result = self.make(CLIENTS)
        self.assertEqual(result, Result(0, f"Wrote {LISTING}: 3 notes.\n\n{UP_TO_DATE}", ""))
        page = (ROOT / "docs/specs/formats/listing.md").read_text(encoding="utf-8")
        example = re.search(r"```markdown\n(<!-- folderflow.*?)```", page, re.DOTALL)
        self.assertEqual(self.read(), example[1])

    def test_a_sorted_field_is_always_shown(self) -> None:
        """FSD-004.1, R4.04: It joins the chosen ones, once."""
        self.make(CLIENTS, "--collection", "clients", "--sort", "next", "--fields", "stage, stage")
        self.assertIn("| Note | stage | next |\n|---|---|---|\n", self.read())

    def test_a_listing_can_have_only_titles(self) -> None:
        """FSD-004.1, R4.01: Without settings, the titles decide."""
        self.make(CLIENTS, "--collection", "./clients/")
        self.assertIn("| fields: - | sort: - |", self.read())
        self.assertIn("\n3 notes, sorted by title.\n\n| Note |\n|---|\n", self.read())
        self.assertEqual(self.read_titles(), ["Hill Café", "Lakeside Bakery", "山田工務店"])
        self.assertEqual(self.build(), Result(0, UP_TO_DATE, ""))

    def test_the_workspace_itself_can_be_a_collection(self) -> None:
        """FSD-004.1, R4.01: Then its own name is the title."""
        result = self.make({"one.md": "", "kit/two.md": ""}, "--collection", ".")
        self.assertIn("\nNot listed: 1 note in folders inside the workspace.\n", result.output)
        self.assertIn(f"\n# {self.folder.name.replace('_', '')[:3]}", self.read("_listing.md"))
        self.assertEqual(self.read_titles("_listing.md"), ["one"])

    def test_only_notes_are_listed(self) -> None:
        """FSD-004.3, R4.01: Not README, "_" or other files."""
        others = ["README.md", "readme.MD", "_draft.md", "photo.png", "plan.txt"]
        self.make(CLIENTS | {f"clients/{name}": "# No\n" for name in others})
        self.assertEqual(len(self.read_titles()), 3)
        self.make({"clients/LOUD.MD": "# Loud\n"})
        self.assertIn("Loud", self.read_titles())

    def test_notes_further_down_are_counted(self) -> None:
        """FSD-004.3, R4.01: They aren't listed, and it says so."""
        deeper = {"clients/old/a.md": "", "clients/old/b/c.md": "", "clients/old/README.md": ""}
        result = self.make(CLIENTS | deeper | {"clients-old/d.md": ""})
        self.assertIn("\nNot listed: 2 notes in folders inside clients.\n", result.output)
        self.assertEqual(len(self.read_titles()), 3)
        self.assertEqual(json.loads(self.build("--json").output)["not_listed"], 2)
        self.assertNotIn("Not listed", self.make({"kit/a.md": ""}, "--collection", "kit").output)

    def test_where_a_title_comes_from(self) -> None:
        """FSD-004.4, R4.01: A heading, the field, then the name."""
        notes = {
            "a.md": (
                "---\ntitle: No\n---\n## No\n\n> # No\n\n```\n# No\n```\n\n#\n# A *b* `c`\n# No\n"
            ),
            "b.md": "---\ntitle: From the field\n---\n## No\n",
            "c d.md": "## No\n",
            "e.md": "Under\nlined\n===\n",
            "f.md": "---\ntitle: [a, list]\n---\n",
        }
        self.make({f"kit/{name}": text for name, text in notes.items()}, "--collection", "kit")
        titles = self.read_titles("kit/_listing.md")
        self.assertEqual(titles, ["A b c", "c d", "f", "From the field", "lined"])


class Order(ListingTest):
    """How notes are sorted, and that nothing else changes the file."""

    def sort(self, values: dict[str, str]) -> list[str]:
        """Return the names of notes with these values, sorted."""
        files = {f"kit/{name}.md": f"---\nx: {value}\n---\n" for name, value in values.items()}
        result = self.make(files, "--collection", "kit", "--sort", "x")
        self.assertEqual(result.code, 0, result.output)
        return self.read_titles("kit/_listing.md")

    def test_dates_and_numbers_sort_by_value(self) -> None:
        """FSD-004.5, R4.04: 9 comes before 10, and text after both."""
        values = {"a": "10", "b": "9", "c": "-3", "d": "beta", "e": "Alpha", "f": "+9", "g": "1.5"}
        self.assertEqual(self.sort(values), ["c", "b", "f", "a", "g", "e", "d"])
        dates = {"a": "2027-02-01", "b": "2026-12-31", "c": "2027-01-05"}
        dates |= {name: "" for name in "defg"}
        self.assertEqual(self.sort(dates)[:3], ["b", "c", "a"])

    def test_a_giant_number_is_text(self) -> None:
        """FSD-004.5, R4.04: Python can't read one with 5,000 digits."""
        self.assertEqual(self.sort({"a": "9" * 5000, "b": "10"}), ["b", "a"])

    def test_notes_without_a_value_come_last(self) -> None:
        """FSD-004.5, R4.04: Among themselves, the titles decide."""
        self.assertEqual(self.sort({"B": "", "a": '""', "c": "z", "d": "z"}), ["c", "d", "a", "B"])

    def test_another_day_gives_the_same_file(self) -> None:
        """FSD-004.6, R4.04: Nothing in it depends on when it's made."""
        self.make(CLIENTS)
        before = self.read()
        (self.folder / LISTING).unlink()
        with mock.patch("time.time", return_value=2e9):
            self.build(*SHOWN)
        self.assertEqual(self.read(), before)
        self.make({"clients/hill-cafe.md": "---\nstage: won\n---\n"})
        self.assertNotEqual(self.read(), before)

    def test_windows_line_ends_change_nothing(self) -> None:
        """FSD-004.6, R4.04: Neither in a note, nor in the listing."""
        self.make(CLIENTS)
        for path in (self.folder / "clients").iterdir():
            path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
        self.assertEqual(self.build("--check"), Result(0, UP_TO_DATE, ""))
        self.assertEqual(self.build(), Result(0, UP_TO_DATE, ""))


class Refreshing(ListingTest):
    """Listings that are there already."""

    def test_a_refresh_uses_the_stored_settings(self) -> None:
        """FSD-004.2, R4.01: Each listing keeps its own."""
        self.make(CLIENTS)
        self.make({"kit/a.md": "---\nkind: x\n---\n"}, "--collection", "kit", "--fields", "kind")
        changed = {"clients/new.md": "---\nnext: 2027-01-01\n---\n", "kit/b.md": ""}
        result = self.make(changed, "--allow-empty")
        self.assertEqual(result.code, 0)
        self.assertIn(f"Wrote {LISTING}: 4 notes.\nWrote kit/_listing.md: 2", result.output)
        self.assertEqual(self.read_titles()[0], "new")
        self.assertIn("| Note | stage | next |", self.read())
        self.assertIn("| Note | kind |\n", self.read("kit/_listing.md"))

    def test_one_collection_can_be_refreshed_alone(self) -> None:
        """FSD-004.1, R4.01: Without new settings, it keeps the old."""
        self.make(CLIENTS)
        self.make({"clients/new.md": ""}, "--collection", "clients")
        self.assertIn("| Note | stage | next |", self.read())
        self.build("--collection", "clients", "--fields", "stage")
        self.assertIn("| Note | stage |\n", self.read())
        self.assertIn("sorted by title.", self.read())

    def test_check_reports_and_writes_nothing(self) -> None:
        """FSD-004.7, R4.01: Out of date and missing are findings."""
        flags = "--collection clients --fields stage,next --sort next"
        missing = f"{LISTING}: there is no listing here yet. Run build_listing.py with `{flags}`."
        self.assertEqual(self.find(self.make(CLIENTS, *SHOWN, "--check")), [missing])
        self.assertNotIn("_listing.md", list_names(self.folder / "clients"))
        self.build(*SHOWN)
        before = self.read()
        write_files(self.folder, {"clients/new.md": ""})
        self.assertEqual(self.assert_untouched(before, "--check"), [OUT_OF_DATE])

    def test_check_passes_when_up_to_date(self) -> None:
        """FSD-004.7, R4.01: Then there's nothing to say."""
        self.make(CLIENTS)
        self.assertEqual(self.build("--check"), Result(0, UP_TO_DATE, ""))
        self.assertEqual(self.build(*SHOWN, "--check"), Result(0, UP_TO_DATE, ""))

    def test_an_empty_collection_loses_its_listing(self) -> None:
        """FSD-004.10, R4.03: All notes are gone, so it goes too."""
        self.make(CLIENTS)
        for name in CLIENTS:
            (self.folder / name).unlink()
        self.assertEqual(self.assert_untouched(self.read(), "--check"), [OUT_OF_DATE])
        result = self.build()
        done = (
            f"Deleted {LISTING}: its notes are gone.\n\n0 findings. Checked 1 listing, 0 notes.\n"
        )
        self.assertEqual(result, Result(0, done, ""))
        self.assertEqual(list_names(self.folder / "clients"), [])

    def test_skipped_notes_are_not_gone(self) -> None:
        """FSD-004.10, R4.03: Git may ignore the notes, for example."""
        with git_repository() as self.folder:
            self.make(CLIENTS)
            run_git("add", LISTING)
            write_files(self.folder, {".gitignore": "clients/*\n"})
            found = self.assert_untouched(self.read())
            message = "every note here was skipped, so this listing is left alone."
            self.assertEqual(found, [f"{LISTING}: {message}"])
            self.assertEqual(self.build("--include-ignored").code, 0)

    def test_json_says_what_changed(self) -> None:
        """FSD-004.1, FSD-004.10, R4.01: Written and deleted files."""
        found = json.loads(self.make(CLIENTS, *SHOWN, "--json").output)
        self.assertEqual((found["written"], found["deleted"]), ([LISTING], []))
        self.assertEqual(found["checked"], {"listings": 1, "notes": 3})
        for name in CLIENTS:
            (self.folder / name).unlink()
        found = json.loads(self.build("--json").output)
        self.assertEqual((found["written"], found["deleted"]), ([], [LISTING]))


class LeftAlone(ListingTest):
    """Files that the tool may not touch."""

    def test_a_hand_edited_listing_is_left_alone(self) -> None:
        """FSD-004.8, R4.03: The message says how to get out of it."""
        self.make(CLIENTS)
        edited = self.read().replace("| found |", "| won |")
        write_files(self.folder, {LISTING: edited, "clients/new.md": ""})
        message = (
            f"{LISTING}: somebody edited this listing by hand, so it's left alone. Put the change"
            " in the note it belongs to, delete this file, then run the tool with"
            " `--collection clients --fields stage,next --sort next`."
        )
        for flags in ((), SHOWN, ("--check",)):
            self.assertEqual(self.assert_untouched(edited, *flags), [message])

    def test_a_folder_with_a_space_gets_quotes(self) -> None:
        """FSD-004.8, R4.03: The flags can be copied as they are."""
        self.make({"old clients/a.md": ""}, "--collection", "old clients")
        place = "old clients/_listing.md"
        write_files(self.folder, {place: self.read(place) + "x"})
        self.assertIn('with `--collection "old clients"`.', self.find(self.build())[0])

    def test_a_hand_written_listing_is_left_alone(self) -> None:
        """FSD-004.9, R4.03: With notes, and without any."""
        message = "this listing wasn't made by the tool, so it's left alone."
        message = f"{LISTING}:1: {message} Rename it, then run the tool again."
        first = "<!-- folderflow listing 1 | fields: {} | sort: - | check: 5e1486f1edd0 -->\n"
        for text in ("# Clients\n", "", first.format("a b"), first.format("a").replace("1", "2")):
            write_files(self.folder, CLIENTS | {LISTING: text})
            for flags in ((), SHOWN, ("--check",)):
                self.assertEqual(self.assert_untouched(text, *flags), [message])
            for name in CLIENTS:
                (self.folder / name).unlink()
            self.assertEqual(self.assert_untouched(text), [message])

    def test_a_shortcut_or_folder_is_left_alone(self) -> None:
        """FSD-004.9, R4.03: Whatever has the name, it stays."""
        write_files(self.folder, CLIENTS | {"mine.txt": "mine"})
        make_shortcut(self.folder / LISTING, self.folder / "mine.txt")
        found = self.find(self.build(*SHOWN))
        message = f"{LISTING}: this was skipped (a shortcut), so it's left alone."
        self.assertEqual(found, [f"{message} Rename it, then run the tool again."])
        self.assertTrue((self.folder / LISTING).is_symlink())
        (self.folder / LISTING).unlink()
        (self.folder / LISTING).mkdir()
        found = self.find(self.build(*SHOWN))
        self.assertIn(f"{LISTING}: something else has this name", found[0])

    def test_an_ignored_listing_is_left_alone(self) -> None:
        """FSD-004.9, R4.03: Unless the flag includes it."""
        with git_repository() as self.folder:
            self.make(CLIENTS | {".gitignore": "_listing.md\n"})
            write_files(self.folder, {"clients/new.md": ""})
            found = self.assert_untouched(self.read(), *SHOWN)
            self.assertIn("(git ignores it), so it's left alone. Add --include-ignored", found[0])
            self.assertEqual(self.build("--include-ignored").code, 0)
            self.assertIn("new", self.read_titles())

    def test_a_listing_that_cannot_be_read_is_left_alone(self) -> None:
        """FSD-004.9, R4.03: It could be anything."""
        write_files(self.folder, CLIENTS)
        (self.folder / LISTING).write_bytes(b"\xff")
        found = self.find(self.build(*SHOWN))
        self.assertEqual(
            found, [f"{LISTING}: this file isn't UTF-8 text. Save it again as UTF-8."]
        )
        self.assertEqual((self.folder / LISTING).read_bytes(), b"\xff")

    def test_a_failed_write_is_a_finding(self) -> None:
        """FSD-004.11, R4.01: A full disk isn't a traceback."""
        write_files(self.folder, CLIENTS)
        full = OSError(28, "No space left on device")
        with mock.patch.object(build_listing, "write_text", side_effect=full):
            found = self.find(self.build(*SHOWN))
        message = "this file can't be written: No space left on device."
        self.assertEqual(found, [f"{LISTING}: {message}"])
        self.build(*SHOWN)
        for name in CLIENTS:
            (self.folder / name).unlink()
        with mock.patch.object(Path, "unlink", side_effect=full):
            self.assertIn("this file can't be deleted: No space", self.find(self.build())[0])


class Problems(ListingTest):
    """Notes that don't fit, and flags that don't."""

    def complain(self, files: dict[str, str], *arguments: str) -> list[str]:
        """Return the findings, and expect no listing."""
        found = self.find(self.make(CLIENTS | files, *arguments))
        self.assertNotIn("_listing.md", list_names(self.folder / "clients"))
        return found

    def test_a_broken_note_stops_the_listing(self) -> None:
        """FSD-004.11, R4.01: Unreadable, broken or a list."""
        (self.folder / "clients").mkdir()
        (self.folder / "clients/bad.md").write_bytes(b"\xff")
        message = "clients/bad.md: this file isn't UTF-8 text. Save it again as UTF-8."
        self.assertEqual(self.complain({}), [message])
        message = "clients/bad.md:2: this line of the header isn't `name: value`."
        self.assertEqual(self.complain({"clients/bad.md": "---\noops\n---\n"}), [message])
        message = "clients/bad.md: `tags` isn't a single line of text, so a listing can't show it."
        message += " Put quotes around it, or leave it out of the listing."
        tags = {"clients/bad.md": "---\ntags: [a, b]\n---\n"}
        self.assertEqual(self.complain(tags, *SHOWN[:3], "tags"), [message])
        self.assertEqual(self.build(*SHOWN).code, 0)

    def test_mixed_dates_are_a_finding(self) -> None:
        """FSD-004.12, R4.04: In the field to sort by, not elsewhere."""
        path = "clients/lakeside-bakery.md"
        for other in ("12 Jan 2027", "2027-02-30", "20270131", "5"):
            message = f"{path}: `next` is a date in other notes, and `{other}` here."
            files = {path: f"---\nstage: x\nnext: {other}\n---\n"}
            self.assertEqual(self.complain(files), [f"{message} Write it like 2027-01-31."])
        self.assertEqual(self.build(*SHOWN[:4], "--sort", "stage").code, 0)

    def test_a_field_nobody_has_is_a_finding(self) -> None:
        """FSD-004.13, R4.04: It's probably a spelling mistake."""
        message = "clients: no note here has a `stagee`."
        message += " Check the spelling, or leave it out of the listing."
        for flag in ("--fields", "--sort"):
            self.assertEqual(self.complain({}, *SHOWN[:2], flag, "stagee"), [message])
        self.make({"clients/new.md": "---\nstagee:\n---\n"}, *SHOWN[:2], "--sort", "stagee")
        self.assertIn("| Note | stagee |", self.read())

    def test_a_folder_without_notes_is_a_finding(self) -> None:
        """FSD-004.3, R2.02: Unless empty was allowed."""
        write_files(self.folder, {"kit/README.md": ""})
        message = "kit: there are no notes here, so there's nothing to list."
        self.assertEqual(self.find(self.build("--collection", "kit")), [message])
        self.assertEqual(self.build("--collection", "kit", "--allow-empty").code, 0)
        self.assertEqual(list_names(self.folder / "kit"), ["README.md"])

    def test_no_listing_anywhere_is_a_failure(self) -> None:
        """FSD-004.2, R2.02: A refresh of nothing checked nothing."""
        result = self.make(CLIENTS, "--check")
        self.assertEqual(result.code, 1)
        self.assertIn(f"{self.folder}: no listings, so nothing was checked", result.errors)

    def test_wrong_flags_stop(self) -> None:
        """FSD-004.1, R2.01: Nothing is written then."""
        write_files(self.folder, CLIENTS | {"clients/templates/a.md": "", "notes.md": ""})
        names = {
            "client": "there is no such folder in the workspace",
            "Clients": "there is no such folder in the workspace",
            "notes.md": "there is no such folder in the workspace",
            "../clients": "there is no such folder in the workspace",
            "": "there is no such folder in the workspace",
            "clients/templates": "this folder was skipped (a template folder)",
        }
        for name, message in names.items():
            with self.subTest(name):
                result = self.build("--collection", name)
                self.assertEqual((result.code, result.output), (2, ""))
                self.assertIn(f"error: --collection {name}: {message}\n", result.errors)
        for flags in (["--fields", "a"], ["--sort", "a"], ["--sort", "a", "--check"]):
            result = self.build(*flags)
            self.assertEqual(result.code, 2)
            self.assertIn("error: --fields and --sort need --collection\n", result.errors)
        for flags in (["--fields", "a,,b"], ["--fields", ""], ["--sort", "a b"], ["--sort", "-"]):
            result = self.build("--collection", "clients", *flags)
            self.assertEqual(result.code, 2)
            self.assertIn("can't be the name of a field", result.errors)
        self.assertNotIn("_listing.md", list_names(self.folder / "clients"))


class OddText(ListingTest):
    """Any title, any value and any name."""

    def test_odd_names_and_titles_still_work(self) -> None:
        """FSD-004.14, R2.06: Links work, and rows are whole."""
        odd = {
            "a|b": "a\\|b",
            "a\\|b": "a\\\\\\|b",
            "[x](y.md)": "\\[x\\](y.md)",
            "<b> <!-- c": "\\<b> \\<!-- c",
            "`a|b`": "\\`a\\|b\\`",
            "*a* _b_ a_b": "\\*a\\* \\_b\\_ a_b",
            "~~a~~ ~5": "\\~\\~a\\~\\~ ~5",
            "&amp; & b": "\\&amp; & b",
            "\\": "\\\\",
            "Größe 会议 记录": "Größe 会议 记录",
            "¿Qué? (1)": "¿Qué? (1)",
        }
        files = {
            f"kit/{number}.md": f"---\nx: '{words}'\n---\n" for number, words in enumerate(odd)
        }
        names = ["a b", "a#b", "a%20b", "(a", "a_b_", "a&amp;b", "会议\u3000记录", "é", "'a'", "-"]
        files |= {f"kit/{name}.md": "# T\n" for name in names}
        result = self.make(files, "--collection", "kit", "--fields", "x")
        self.assertEqual(result.code, 0, result.output)
        rows = self.read("kit/_listing.md").splitlines()[7:]
        self.assertEqual({len(common.split_cells(row)) for row in rows}, {4})
        text = self.read("kit/_listing.md")
        for number, written in enumerate(odd.values()):
            self.assertIn(f"\n| [{number}]({number}.md) | {written} |\n", text)
        links = run_main(check_links, self.folder)
        found = f"0 findings. Checked {len(files) + 1} files, {len(files)} links.\n"
        self.assertEqual(links.output, found)

    def test_odd_titles_stay_one_link(self) -> None:
        """FSD-004.14, R2.06: The title's own marks don't count."""
        for title in ("a ] b", "[a](b.md)", "a \\", "a | b", "a <b c", "` a"):
            text = build_listing.write_listing(
                "kit", [build_listing.Note("kit/a.md", title, {})], build_listing.Settings()
            )
            with self.subTest(title):
                links = common.read_page(text).links
                self.assertEqual([link.target for link in links], ["a.md"])

    def test_a_name_that_is_not_text_is_a_finding(self) -> None:
        """FSD-004.14, R2.06: A listing couldn't hold it."""
        write_files(self.folder, {"kit/a.md": ""})
        try:
            (self.folder / "kit/b\udcff.md").write_text("", encoding="utf-8")
        except (OSError, UnicodeError):
            self.skipTest("this computer only allows names that are text")
        result = self.build("--collection", "kit", "--json")
        found = json.loads(result.output)["findings"]
        self.assertEqual(found[0]["message"], "this file's name isn't valid text. Rename it.")

    def test_many_notes_are_quick(self) -> None:
        """FSD-004.6: 5,000 notes take a few seconds, not 30."""
        note = "---\nstage: sent\nnext: 2027-01-12\n---\n\n# A title\n\nSome text.\n"
        write_files(self.folder, {f"clients/{number}.md": note for number in range(5000)})
        start = time.process_time()
        self.assertEqual(self.build(*SHOWN).code, 0)
        self.assertLess(time.process_time() - start, 30)


if __name__ == "__main__":
    unittest.main()
