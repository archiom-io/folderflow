"""Tests for the quote check (FSD-005)."""

import json
import tempfile
import time
import unicodedata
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

verify_quotes = load_script("skills/folderflow/scripts/verify_quotes.py")
common = load_script("skills/folderflow/scripts/_common.py")
count = common.count
FIXTURE = ROOT / "tests/fixtures/sources"

LEE_NOTE = """---
kind: interview
year: 2026
---

# Dr Lee on stopping early

Why the sleep trial ended two weeks before its date.

> {quote}
>
> [Lee interview, lines 3-4](../texts/lee.txt#L3-L4)
"""

LEE_TEXT = (
    "line one\n"
    "line two\n"
    "We stopped the trial in week six,\n"
    "not five, because two people fell ill.\n"
)


def note(body: str) -> str:
    """Wrap body in a note with a minimal header."""
    return f"---\nkind: note\n---\n\n{body}\n"


class QuoteTest(unittest.TestCase):
    """A test with a small workspace of its own."""

    def setUp(self) -> None:
        """Make an empty folder."""
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name).resolve()

    def check(self, files: dict[str, str], *arguments: str) -> Result:
        """Write some files, and run the tool on the folder."""
        write_files(self.folder, files)
        return run_main(verify_quotes, self.folder, *arguments)

    def find(self, files: dict[str, str], *arguments: str) -> list[str]:
        """Write some files, and return the lines with findings."""
        result = self.check(files, *arguments)
        findings, line, _ = result.output.rpartition("\n\n")
        self.assertEqual(result.code, 1 if line else 0)
        return findings.splitlines()


class FindingQuotes(QuoteTest):
    """How quotes are found in Markdown files."""

    def test_quotes_are_found_in_every_file(self) -> None:
        """FSD-005.1, R5.01: In every Markdown file."""
        files = {
            "a.md": "> Alpha sentence\n>\n> [a](src.txt#L1)\n",
            "sub/B.MD": "> Beta sentence\n>\n> [b](../src.txt#L2)\n",
            "src.txt": "Alpha sentence\nBeta sentence\n",
        }
        result = self.check(files)
        self.assertEqual(result.code, 0)
        self.assertEqual(result.output, "0 findings. Checked 2 quotes, 2 files.\n")
        # Quotes inside code blocks or HTML comments are ignored.
        with tempfile.TemporaryDirectory() as fresh:
            hidden = {
                "a.md": "```\n> Fake\n>\n> [x](missing.txt)\n```\n<!--\n> Fake\n-->\n",
                "b.md": "> Alpha sentence\n>\n> [a](src.txt#L1)\n",
                "src.txt": "Alpha sentence\n",
            }
            write_files(Path(fresh), hidden)
            res = run_main(verify_quotes, fresh)
            self.assertEqual(res.code, 0)

    def test_quotes_in_list_items_and_nested_blocks(self) -> None:
        """FSD-005.1, R5.01: In lists and nested quotes."""
        files = {
            "src.txt": "First line\nSecond line\nThird line\nFourth line\n",
            "a.md": (
                "- > First line\n"
                "  >\n"
                "  > [1](src.txt#L1)\n"
                "- intro\n"
                "      > Second line\n"
                "      >\n"
                "      > [2](src.txt#L2)\n"
                "> > Third line\n"
                "> >\n"
                "> > [3](src.txt#L3)\n"
                "\n"
                "    > Not a quote\n"
                "    >\n"
                "    > [bad](missing.txt)\n"
            ),
            "b.md": ("- > First line\n> Second line\n>\n> [2](src.txt#L2)\n"),
        }
        result = self.check(files)
        self.assertEqual(result.code, 0)
        self.assertEqual(
            result.output,
            "0 findings. Checked 4 quotes, 2 files.\nNot checked: 1 quote without a source.\n",
        )

    def test_link_forms_and_reference_definitions(self) -> None:
        """FSD-005.1, R5.01: Every form of a link works."""
        files = {
            "a b (1).txt": "Exact words here.\n",
            "a.md": (
                '> Exact words here.\n>\n> [one](<a b (1).txt> "Title")\n\n'
                "> Exact words here.\n>\n> [two [ok]](a%20b%20(1).txt 'Title')\n\n"
                "> Exact words here.\n>\n> [three][ref]\n\n"
                "> Exact words here.\n>\n> [ref][]\n\n"
                "> Exact words here.\n>\n> [ref]\n\n"
                "> Exact words here.\n>\n> [img ![x](p.png)](<a b (1).txt>)\n\n"
                "> Exact words here.\n>\n> <https://example.com/talk>\n\n"
                "[ref]: <a b (1).txt>\n"
            ),
            "b.md": (
                "> Exact words here.\n>\n> ![alt](<a b (1).txt>)\n\n"
                "> Exact words here.\n>\n> [missing][nope]\n\n"
                "> Exact words here.\n>\n> [empty]()\n\n"
                "> Exact words here.\n> [same para](<a b (1).txt>)\n\n"
                "> Exact words here.\n>\n> [dot](<a b (1).txt>).\n\n"
                "> Exact words here.\n>\n> [1](<a b (1).txt>) [2](<a b (1).txt>)\n"
            ),
        }
        result = self.check(files)
        self.assertEqual(result.code, 1)
        self.assertIn(
            "a.md:25: the source `https://example.com/talk` is a web page", result.output
        )
        self.assertIn("1 finding. Checked 7 quotes, 2 files.", result.output)
        self.assertIn("Not checked: 6 quotes without a source.", result.output)

    def test_a_note_needs_a_source_for_every_quote(self) -> None:
        """FSD-005.10, R5.01: A note does, a draft doesn't."""
        msg = "this quote doesn't say where it's from. End it with a link to its source."
        files = {
            "note.md": note("> Unsourced words\n\n> Sourced\n>\n> [s](s.txt)"),
            "draft.md": "> Draft words\n\n> Draft two\n\n> Sourced\n>\n> [s](s.txt)\n",
            "s.txt": "Sourced\n",
        }
        result = self.check(files)
        self.assertEqual(result.code, 1)
        self.assertEqual(
            result.output,
            f"note.md:5: {msg}\n\n"
            "1 finding. Checked 2 quotes, 2 files.\n"
            "Not checked: 2 quotes without a source.\n",
        )

    def test_callouts_are_left_out(self) -> None:
        """FSD-005.10, R5.01: Callouts don't count."""
        files = {
            "note.md": note(
                "> [!NOTE]\n> Helpful hint.\n\n"
                "> [!tip]- Title\n> Hidden hint.\n\n"
                "> > [!WARNING]\n> > Nested hint.\n\n"
                "> Actual words\n>\n> [s](s.txt)"
            ),
            "s.txt": "Actual words\n",
        }
        result = self.check(files)
        self.assertEqual(result.code, 0)
        self.assertEqual(result.output, "0 findings. Checked 1 quote, 1 file.\n")
        alone = self.check(files, "--file", "note.md")
        self.assertEqual(alone.code, 0)
        self.assertEqual(alone.output, "0 findings. Checked 1 quote, 1 file.\n")

    def test_unclosed_header_and_header_problems(self) -> None:
        """FSD-005.10, R5.01: An open header still counts."""
        files = {
            "open.md": "---\nkind: note\n\n> Unsourced\n",
            "bad.md": "---\nkind: bad: value\n---\n\n> Words\n>\n> [s](s.txt)\n",
            "s.txt": "Words\n",
        }
        result = self.check(files, "--json")
        self.assertEqual(result.code, 1)
        data = json.loads(result.output)
        found = [(f["rule"], f["path"], f["line"]) for f in data["findings"]]
        self.assertEqual(found, [("header", "open.md", 1), ("quote", "open.md", 4)])

    def test_unclosed_code_and_comments(self) -> None:
        """FSD-005.1, R5.01: Open code is a finding."""
        files = {
            "a.md": "```\n> Hidden\n",
            "b.md": "> Words\n>\n> [s](s.txt)\n",
            "s.txt": "Words\n",
        }
        result = self.check(files, "--json")
        self.assertEqual(result.code, 1)
        data = json.loads(result.output)
        self.assertEqual(data["findings"][0]["rule"], "read")
        self.assertEqual(data["findings"][0]["path"], "a.md")
        self.assertEqual(data["findings"][0]["line"], 1)

    def test_where_a_quote_ends(self) -> None:
        """FSD-005.1: Each item of a list has a quote of its own."""
        quote = "> Words\n  >\n  > [s](s.txt)\n"
        for page, number in (
            (f"- {quote}- {quote}", 2),
            (f"1. - {quote}", 1),
            (f"- a\n\n  {quote}", 1),
            (f"- a\n    - {quote}", 1),
            ("    - > Words\n    >\n    > [s](s.txt)\n", 0),
            ("    > Words\n    >\n    > [s](s.txt)\n", 0),
            (f"- {quote}> Words\n>\n> [s](s.txt)\n", 2),
            ("- a\n\nb\n\n    > No\n    >\n    > [n](n.txt)\n\n> Words\n>\n> [s](s.txt)\n", 1),
        ):
            with self.subTest(page):
                result = self.check({"s.txt": "Words\n", "a.md": page})
                self.assertIn(f"0 findings. Checked {count(number, 'quote')}", result.output)
        eof = self.check({"a.md": "---\nkind: note\n---\n\n> one"})
        self.assertEqual(eof.code, 1)
        self.assertIn("a.md:5: this quote doesn't say where it's from.", eof.output)

    def test_what_is_a_link_to_a_source(self) -> None:
        """FSD-005.1: One whole link does, and anything else doesn't."""
        good = (
            "[a \\] b](s.txt)",
            "[\\]](s.txt)",
            "[a](/s.txt)",
            "[a]( s.txt )",
            "[a](s.txt (T))",
            "[a](s.txt?x=1)",
        )
        bad = (
            "[a(s.txt)",
            "[(s.txt)",
            "a](s.txt)",
            "[a](<unclosed)",
            '[a](<s.txt>"T")',
            "[nope]",
            "[a](s.txt",
            '[a](s.txt "T)',
            "[a](s.txt) b",
            "[a][b",
            "[a] [b]",
            "[]",
            "(a)",
            "<a>",
        )
        files = {"s.txt": "Words\n"}
        for number, link in enumerate((*good, *bad)):
            files[f"sub/{number:02}.md"] = f"> Words\n>\n> {link}\n"
        files = {
            name.replace("sub/", "") if "/s.txt" not in text else name: text
            for name, text in files.items()
        }
        result = self.check(files)
        self.assertIn(f"0 findings. Checked {len(good)} quotes", result.output)
        self.assertIn(f"Not checked: {len(bad)} quotes without", result.output)
        with tempfile.TemporaryDirectory() as fresh:
            refs = {
                "s.txt": "Words\n",
                "a.md": "> Words\n>\n> [ref] extra\n\n[ref]: s.txt\n",
            }
            write_files(Path(fresh), refs)
            ref_res = run_main(verify_quotes, fresh)
        self.assertEqual(ref_res.code, 1)
        self.assertIn("0 findings. Checked 0 quotes", ref_res.output)
        self.assertIn("Not checked: 1 quote without", ref_res.output)


class CheckingWords(QuoteTest):
    """How quote words are compared with their sources."""

    def test_the_exact_words_pass(self) -> None:
        """FSD-005.2, R5.01: The exact words pass."""
        files = {
            "sources/lee.md": LEE_NOTE.format(quote="We stopped the trial in week six, not five"),
            "texts/lee.txt": LEE_TEXT,
        }
        result = self.check(files)
        self.assertEqual(result.code, 0)
        self.assertEqual(result.output, "0 findings. Checked 1 quote, 1 file.\n")

    def test_a_changed_word_fails(self) -> None:
        """FSD-005.2, R5.01: One changed word is found."""
        files = {
            "sources/lee.md": LEE_NOTE.format(quote="We stopped the trial in week five"),
            "texts/lee.txt": LEE_TEXT,
        }
        result = self.check(files)
        self.assertEqual(result.code, 1)
        self.assertEqual(
            result.output,
            "sources/lee.md:10: `We stopped the trial in week five` isn't in"
            " texts/lee.txt on lines 3-4."
            " The quote says `five`, the source says `six, not five, because two peo`.\n\n"
            "1 finding. Checked 1 quote, 1 file.\n",
        )

    def test_only_the_named_lines_count(self) -> None:
        """FSD-005.3, R5.01: Other lines don't count."""
        files = {
            "src.txt": "Alpha line\nBeta line\nGamma line\n",
            "a.md": "> Alpha line\n>\n> [ok](src.txt#L1)\n",
            "b.md": "> Alpha line\n>\n> [wrong](src.txt#L2-L3)\n",
        }
        found = self.find(files)
        self.assertEqual(
            found,
            [
                "b.md:1: `Alpha line` isn't in src.txt on lines 2-3."
                " It's elsewhere in that file, so the line numbers are wrong."
            ],
        )

    def test_quotes_in_seven_languages(self) -> None:
        """FSD-005.4, R5.03: The example files pass."""
        result = run_main(verify_quotes, FIXTURE)
        self.assertEqual(result.code, 0)
        self.assertEqual(result.output, "0 findings. Checked 8 quotes, 2 files.\n")

    def test_invented_quotes_fail_in_every_language(self) -> None:
        """FSD-005.4, R5.03: One changed word fails."""
        text = (FIXTURE / "texts/languages.txt").read_text(encoding="utf-8")
        bad = [
            "We moved the morning workshop to Friday",
            "Cambiamos la reunión de la mañana al viernes",
            "Wir haben die Besprechung am Morgen auf Freitag verlegt",
            "我们把早上的讨论改到了星期五",
            "午前の打ち合わせは金曜日に移しました",
            "오전 회의를 금요일로 옮겼습니다",
            "เราย้ายการประชุมช่วงเช้าไปวันศุกร์",
        ]
        pages = {
            f"n{index}.md": f"> {line}\n>\n> [s](languages.txt#L{index})\n"
            for index, line in enumerate(bad, start=1)
        }
        pages["languages.txt"] = text
        found = self.find(pages)
        self.assertEqual(len(found), 7)

    def test_word_forms_and_normalization(self) -> None:
        """FSD-005.4, R5.03: What counts as the same."""
        decomposed = unicodedata.normalize("NFD", "café")
        composed = unicodedata.normalize("NFC", "café")
        files = {
            "src.txt": (
                f"{composed} “hi” ‘yo’ … «ok» 10²\n"
                "non-\nrefundable trans-\nlation 10-\n12\n"
                "word—next well–known\n"
                "你好\u200b世界 ກຂ ຄ \u0e87 ຈ ສ\n"
                "a\u3000，\u3000b a Ａ b\n"
                "Straße si *bold* \\esc\n"
            ),
            "ok.md": (
                f"> {decomposed} \"hi\" 'yo' ... «ok» 10²\n>\n> [1](src.txt#L1)\n\n"
                "> non-refundable translation 10- 12\n>\n> [2](src.txt#L2-L5)\n\n"
                "> non-\n> refundable\n>\n> [3](src.txt#L2-L3)\n\n"
                "> word—next well-known\n>\n> [4](src.txt#L6)\n\n"
                "> 你好 世界 ກຂຄ \u0e87ຈສ\n>\n> [5](src.txt#L7)\n\n"
                "> a，b a Ａ b\n>\n> [6](src.txt#L8)\n\n"
                "> Straße si *bold* \\esc\n>\n> [7](src.txt#L9)\n"
            ),
            "bad.md": (
                "> 102\n>\n> [1](src.txt#L1)\n\n"
                "> 10-12\n>\n> [2](src.txt#L4-L5)\n\n"
                "> aＡb\n>\n> [3](src.txt#L8)\n\n"
                "> Strasse\n>\n> [4](src.txt#L9)\n\n"
                "> sí\n>\n> [5](src.txt#L9)\n\n"
                "> bold\n>\n> [6](src.txt#L9)\n\n"
                "> Café\n>\n> [7](src.txt#L1)\n"
            ),
        }
        # The sixth passes: the stars aren't part of the word.
        found = self.find(files)
        lines = [line.partition(": ")[0] for line in found]
        self.assertEqual(
            lines,
            ["bad.md:1", "bad.md:5", "bad.md:9", "bad.md:13", "bad.md:17", "bad.md:25"],
        )

    def test_korean_spaces_matter(self) -> None:
        """FSD-005.4, R5.03: Korean uses spaces."""
        files = {
            "ko.txt": "오전 회의를 옮겼습니다.\n",
            "ok.md": "> 오전 회의를\n>\n> [k](ko.txt#L1)\n",
            "bad.md": "> 오전회의를\n>\n> [k](ko.txt#L1)\n",
        }
        found = self.find(files)
        self.assertEqual(len(found), 1)
        self.assertTrue(found[0].startswith("bad.md:1: "))

    def test_half_a_word_fails(self) -> None:
        """FSD-005.5, R5.01: Nor does half a number."""
        files = {
            "src.txt": (
                "non-refundable\n"
                "you can't go\n"
                "rate is 1.5 %\n"
                "value is 10²\n"
                "회의록\n"
                "l'homme\n"
                "temp is -5 and −8\n"
                "word—next\n"
                "can't, but can\n"
            ),
            "bad.md": (
                "> refundable\n>\n> [1](src.txt#L1)\n\n"
                "> you can\n>\n> [2](src.txt#L2)\n\n"
                "> 5 %\n>\n> [3](src.txt#L3)\n\n"
                "> 10\n>\n> [4](src.txt#L4)\n\n"
                "> 회의\n>\n> [5](src.txt#L5)\n\n"
                "> homme\n>\n> [6](src.txt#L6)\n\n"
                "> 5\n>\n> [7](src.txt#L7)\n\n"
                "> 8\n>\n> [8](src.txt#L7)\n"
            ),
            "ok.md": (
                "> word\n>\n> [1](src.txt#L8)\n\n"
                "> can\n>\n> [2](src.txt#L9)\n\n"
                "> l'homme\n>\n> [3](src.txt#L6)\n"
            ),
        }
        found = self.find(files)
        self.assertEqual(len(found), 8)
        for line in found:
            self.assertIn("as whole words.", line)

    def test_a_match_can_start_inside_a_failed_one(self) -> None:
        """FSD-005.2, FSD-005.5: Words after a near miss count."""
        files = {
            "src.txt": "He went into into in the end.\n10 10 1\n",
            "a.md": "> into in\n>\n> [1](src.txt#L1)\n\n> 10 1\n>\n> [2](src.txt#L2)\n",
        }
        self.assertEqual(self.find(files), [])

    def test_line_cut_words(self) -> None:
        """FSD-005.5, R5.01: A split word is one word."""
        files = {
            "src.txt": "line one\nnon-\nrefundable item\nother-\nword here\n",
            "bad.md": ("> refundable\n>\n> [1](src.txt#L3)\n\n> other\n>\n> [2](src.txt#L4)\n"),
        }
        found = self.find(files)
        self.assertEqual(len(found), 2)
        for line in found:
            self.assertIn("as whole words.", line)

    def test_a_gap_keeps_the_order(self) -> None:
        """FSD-005.6, R5.01: The parts come in order."""
        files = {
            "texts/lee.txt": LEE_TEXT,
            "ok.md": (
                "> We stopped the trial […] because two people fell ill\n>\n"
                "> [lee](texts/lee.txt#L3-L4)\n\n"
                "> [We] stopped the trial\n>\n"
                "> [lee2](texts/lee.txt#L3)\n"
            ),
            "bad.md": (
                "> because two people […] We stopped the trial\n>\n> [lee](texts/lee.txt#L3-L4)\n"
            ),
        }
        found = self.find(files)
        self.assertEqual(
            found,
            [
                "bad.md:1: `We stopped the trial` isn't in texts/lee.txt on lines 3-4"
                " after the words before the gap."
                " The parts have to be in the same order as in the source."
            ],
        )

    def test_a_gap_needs_lines(self) -> None:
        """FSD-005.6, R5.01: A gap needs line numbers."""
        files = {
            "src.txt": "Alpha beta gamma delta\n",
            "bad.md": "> Alpha […] delta\n>\n> [s](src.txt)\n",
            "bad2.md": "> [Alpha] beta\n>\n> [s](src.txt)\n",
            "ok.md": "> Alpha […] delta\n>\n> [s](src.txt#L1)\n",
        }
        expected = "a quote with a gap needs the lines it comes from, as in `#L12-L14`."
        self.assertEqual(
            self.find(files),
            [f"bad.md:1: {expected}", f"bad2.md:1: {expected}"],
        )

    def test_a_quote_without_words_fails(self) -> None:
        """FSD-005.8, R5.03: Signs alone don't count."""
        files = {
            "src.txt": "Some real words here.\n",
            "bad.md": (
                "> [s](src.txt#L1)\n\n"
                "> […]\n>\n> [s](src.txt#L1)\n\n"
                "> ... [gap] words\n>\n> [s](src.txt#L1)\n\n"
                "> —\n>\n> [s](src.txt#L1)\n"
            ),
            "ok.md": "> 123\n>\n> [s](n.txt#L1)\n",
            "n.txt": "123\n",
        }
        expected = "there are no words to look for in this quote."
        self.assertEqual(
            self.find(files),
            [
                f"bad.md:1: {expected}",
                f"bad.md:3: {expected}",
                f"bad.md:7: {expected}",
                f"bad.md:11: {expected}",
            ],
        )

    def test_the_message_says_where_the_words_differ(self) -> None:
        """FSD-005.13, R5.01: Each kind of message."""
        files = {
            "src.txt": "We stopped the trial in week six\n今天天气很坏\n",
            "a.md": (
                "> We stopped the trial in week seven\n>\n> [1](src.txt#L1)\n\n"
                "> We stopped the trial in week six and more\n>\n> [2](src.txt#L1)\n\n"
                "> Completely different text\n>\n> [3](src.txt#L1)\n\n"
                "> 今天天气很好\n>\n> [4](src.txt#L2)\n\n"
                "> " + ("x" * 70) + "\n>\n> [5](src.txt#L1)\n"
            ),
        }
        found = self.find(files)
        self.assertEqual(
            found,
            [
                "a.md:1: `We stopped the trial in week seven` isn't in src.txt on line 1."
                " The quote says `seven`, the source says `six`.",
                "a.md:5: `We stopped the trial in week six and more` isn't in src.txt"
                " on line 1. The quote says `and more`, and the source ends there.",
                "a.md:9: `Completely different text` isn't in src.txt on line 1.",
                "a.md:13: `今天天气很好` isn't in src.txt on line 2."
                " The quote says `好`, the source says `坏`.",
                f"a.md:17: `{'x' * 57}...` isn't in src.txt on line 1.",
            ],
        )
        # Source ends right at the differing word.
        with tempfile.TemporaryDirectory() as fresh:
            end_files = {
                "end.txt": "We stopped the trial in week \n",
                "b.md": "> We stopped the trial in week five\n>\n> [1](end.txt#L1)\n",
            }
            write_files(Path(fresh), end_files)
            end_res = run_main(verify_quotes, fresh)
        self.assertEqual(end_res.code, 1)
        self.assertEqual(
            end_res.output,
            "b.md:1: `We stopped the trial in week five` isn't in end.txt on line 1."
            " The quote says `five`, and the source ends there.\n\n"
            "1 finding. Checked 1 quote, 1 file.\n",
        )

    def compare(self, source: str, words: str, lines: str = "#L1", name: str = "s.txt") -> str:
        """Return what the tool says about a quote, or an empty text."""
        page = "".join(f"> {line}\n" for line in words.split("\n"))
        with tempfile.TemporaryDirectory() as fresh:
            write_files(Path(fresh), {name: source, "a.md": f"{page}>\n> [s]({name}{lines})\n"})
            result = run_main(verify_quotes, fresh)
        return "" if result.code == 0 else result.output.partition("\n")[0]

    def test_where_a_word_ends(self) -> None:
        """FSD-005.5: Half words fail, whole words pass."""
        half = (
            ("you've gone", "you"),
            ("you've gone", "ve gone"),
            ("well-known", "well"),
            ("costs 1,500 now", "costs 1"),
            ("costs 1,500 now", "500 now"),
            ("at 10:30 today", "at 10"),
            ("at 10:30 today", "30 today"),
            ("minus -5 here", "5 here"),
            ("!-5", "5"),
            ("1,5 a", "5"),
            ("1,5", "1"),
            ("a-b", "a"),
            ("ก\u0e34", "ก"),
            ("x\u0323 here", "x"),
            ("the end", "the en"),
            ("the end", "he end"),
        )
        for source, words in half:
            with self.subTest(source, words=words):
                self.assertIn("as whole words", self.compare(source, words))
        whole = (
            ("you' gone", "you"),
            ("so 'you' said", "you"),
            ("Is it 1, or 5?", "1"),
            ("Is it 1, or 5?", "5"),
            ("1,", "1"),
            ("at 10: start", "at 10"),
            ("a, 5", "5"),
            ("x,5", "x"),
            ("wait - 5 here", "5 here"),
            ("well- known", "well"),
            ("你好世界", "好世"),
            ("用Python写", "Python"),
            ("ก\u0e34ก", "ก"),
            ("a", "a"),
        )
        for source, words in whole:
            with self.subTest(source, words=words):
                self.assertEqual(self.compare(source, words), "")

    def test_words_split_at_the_end_of_a_line(self) -> None:
        """FSD-005.4: A split word is found."""
        same = (
            ("the trans- \n  lation is", "the translation is"),
            ("the well-\nknown one", "the well-known one"),
            ("a well-\nknown trans-\nlation", "a well-known translation"),
            ("the trans\u00ad\nlation", "the translation"),
            ("ab-\ncd ef-\ngh", "ab-cd efgh"),
            ("\na-\nb", "ab"),
            ("a-\nb", "ab"),
            ("a-\nb", "a-b"),
            ("a-\n ", "a-"),
            ("a-\n b", "ab"),
            ("non-refundable", "non-\nrefundable"),
            ("the translation", "the trans-lation"),
        )
        for source, words in same[:-1]:
            with self.subTest(source):
                self.assertEqual(
                    self.compare(source, words, "#L1-L" + str(1 + source.count("\n"))), ""
                )
        self.assertIn("isn't in", self.compare(*same[-1]))
        for source, words in (("a 10-\n12 b", "a 1012 b"), ("a -\nb", "a b"), ("a-\n\nb", "ab")):
            with self.subTest(source):
                self.assertIn("isn't in", self.compare(source, words, ""))

    def test_a_line_range_can_cut_a_word(self) -> None:
        """FSD-005.5: Half of a split word isn't a word."""
        source = "a co-\nop b\n- c\n5-\nd\n"
        self.assertIn("as whole words", self.compare(source, "op", "#L2"))
        self.assertIn("as whole words", self.compare(source, "a co", "#L1"))
        self.assertIn("as whole words", self.compare("-a-\nop b\n", "op", "#L2"))
        self.assertIn("as whole words", self.compare("a-\no b\n", "o", "#L2"))
        self.assertIn("as whole words", self.compare("a-\no\n", "a", "#L1"))
        for words, lines in (("b", "#L2"), ("c", "#L3"), ("5", "#L4"), ("d", "#L5"), ("a", "#L1")):
            with self.subTest(lines):
                self.assertEqual(self.compare(source, words, lines), "")
        self.assertEqual(self.compare("op b\nmid\na-", "op b", "#L1"), "")
        self.assertEqual(self.compare("a-\n你你\n", "你", "#L2"), "")

    def test_the_message_shows_whole_words(self) -> None:
        """FSD-005.13: It starts at the word that differs."""
        long = "one two three four five six seven eight nine ten"
        for source, words, lines, end in (
            (
                f"a {long}",
                f"a b {long}",
                "#L1",
                f"`b {long[:28].rstrip()}`, the source says `{long[:30]}`.",
            ),
            ("the red car", "the reddish car", "#L1", "`reddish car`, the source says `red car`."),
            ("the red", "the red car", "#L1", "`car`, and the source ends there."),
            ("a", "a b", "#L1", "`b`, and the source ends there."),
            ("the red", "a red", "#L1", "s.txt on line 1."),
            ("cat", "at dog", "#L1", "s.txt on line 1."),
            ("abc", "你好", "#L1", "s.txt on line 1."),
            ("ax", "ab", "#L1", "s.txt on line 1."),
            ("a你", "a他", "#L1", "`他`, the source says `你`."),
            ("other\nthe red", "the blue", "#L1-L2", "`blue`, the source says `red`."),
            ("the red", "the blue", "", "s.txt. The quote says `blue`, the source says `red`."),
            ("我们改到了星期二", "我们改到了星期五", "", "`五`, the source says `二`."),
        ):
            with self.subTest(words):
                self.assertTrue(self.compare(source, words, lines).endswith(end))
        exact, longer = "x" * 60, "x" * 61
        self.assertIn(f"`{exact}`", self.compare("a", exact))
        self.assertIn(f"`{longer[:57]}...`", self.compare("a", longer))

    def test_parts_after_a_gap(self) -> None:
        """FSD-005.6: Each one follows the last."""
        source = "red blue red\ngreen\n"
        self.assertEqual(self.compare(source, "red […] blue […] red"), "")
        self.assertIn("after the words before the gap", self.compare(source, "blue […] blue"))
        self.assertIn("after the words before the gap", self.compare("a b", "a […] a"))
        self.assertIn("It's elsewhere in that file", self.compare(source, "red […] green"))
        self.assertTrue(
            self.compare(source, "red […] pink").endswith("`pink` isn't in s.txt on line 1.")
        )

    def test_what_belongs_to_a_caption(self) -> None:
        """FSD-005.12: Names and numbers above a time."""
        time_line = "00:01.000 --> 00:02.000"
        first = (
            f"{time_line}\nHello\n\nintro\n{time_line}\nthere\n7\n"
            f"{time_line}\nyou\nAda\n{time_line}\nsay\n"
        )
        self.assertEqual(self.compare(first, "Hello there you Ada say", "", "s.vtt"), "")
        self.assertIn("isn't in", self.compare(first, "intro", "", "s.vtt"))
        self.assertEqual(self.compare(first, "intro", "", "s.txt"), "")
        self.assertEqual(self.compare("00:01.000 --> 00:02.000\n42", "42", "", "s.vtt"), "")
        self.assertIn(
            "isn't in", self.compare("intro\n00:01.000 --> 00:02.000\n42", "intro", "", "s.vtt")
        )
        self.assertEqual(self.compare(f"Bo\n{time_line}\n{{\\i1}}Hi\n", "Hi", "", "s.srt"), "")
        self.assertEqual(self.compare("Keep <this> word\n", "Keep <this> word", "", "s.txt"), "")


class CheckingSources(QuoteTest):
    """How source links, files, and captions are checked."""

    def test_broken_line_ranges_fail(self) -> None:
        """FSD-005.7, R5.02: Lines that can't be right."""
        files = {
            "src.txt": "one\ntwo\n",
            "empty.txt": "",
            "one.txt": "only one line",
            "a.md": (
                "> one\n>\n> [1](src.txt#intro)\n\n"
                "> one\n>\n> [2](src.txt#)\n\n"
                "> one\n>\n> [3](src.txt#L0)\n\n"
                "> one\n>\n> [4](src.txt#L1-L0)\n\n"
                "> one\n>\n> [5](src.txt#L2-L1)\n\n"
                "> one\n>\n> [6](src.txt#L9)\n\n"
                "> one\n>\n> [7](one.txt#L2)\n\n"
                "> one\n>\n> [8](empty.txt#L1)\n\n"
                "> one\n>\n> [9](src.txt#L1234567890)\n\n"
                "> one\n>\n> [10](src.txt#L٣)\n"
            ),
            "ok.md": "> two\n>\n> [ok](src.txt#L2)\n",
        }
        found = self.find(files)
        self.assertEqual(
            found,
            [
                "a.md:1: `#intro` doesn't name lines. Write `#L3` or `#L12-L14`,"
                " or leave out the part that starts with `#`.",
                "a.md:5: `#` doesn't name lines. Write `#L3` or `#L12-L14`,"
                " or leave out the part that starts with `#`.",
                "a.md:9: `#L0` isn't a line: the first line of a file is `#L1`.",
                "a.md:13: `#L1-L0` isn't a line: the first line of a file is `#L1`.",
                "a.md:17: `#L2-L1` isn't a range of lines:"
                " the first line comes first, as in `#L12-L14`.",
                "a.md:21: `#L9` goes past the end: src.txt has 2 lines.",
                "a.md:25: `#L2` goes past the end: one.txt has 1 line.",
                "a.md:29: `#L1` goes past the end: empty.txt has 0 lines.",
                "a.md:33: `#L1234567890` doesn't name lines. Write `#L3` or `#L12-L14`,"
                " or leave out the part that starts with `#`.",
                "a.md:37: `#L٣` doesn't name lines. Write `#L3` or `#L12-L14`,"
                " or leave out the part that starts with `#`.",
            ],
        )

    def test_a_source_that_cannot_be_read_fails(self) -> None:
        """FSD-005.9, R5.02: Each reason has a message."""
        with tempfile.TemporaryDirectory() as outside:
            (self.folder / "scan.pdf").write_bytes(b"\xff\xfe\x00")
            (self.folder / "hasnul.txt").write_text("hi\x00there\n", encoding="utf-8")
            (self.folder / "dir").mkdir()
            (self.folder / "src.txt").write_text("Real line\n", encoding="utf-8")
            make_shortcut(self.folder / "out", Path(outside))
            files = {
                "a.md": (
                    "> words\n>\n> [1](file:///tmp/a.txt)\n\n"
                    "> words\n>\n> [2](https://example.com/a)\n\n"
                    "> words\n>\n> [3](../outside.txt)\n\n"
                    "> words\n>\n> [4](out/a.txt)\n\n"
                    "> words\n>\n> [5](missing.txt)\n\n"
                    "> words\n>\n> [6](SRC.txt)\n\n"
                    "> words\n>\n> [7](a.md#L1)\n\n"
                    "> words\n>\n> [8](#L1)\n\n"
                    "> words\n>\n> [9](scan.pdf)\n\n"
                    "> words\n>\n> [10](hasnul.txt)\n\n"
                    "> words\n>\n> [11](dir)\n\n"
                    "> words\n>\n> [12](.)\n"
                ),
            }
            found = self.find(files)
        self.assertEqual(
            found,
            [
                "a.md:1: the source `file:///tmp/a.txt` only works on one computer."
                " Save its text in the workspace and cite that.",
                "a.md:5: the source `https://example.com/a` is a web page,"
                " and the tools never use the network."
                " Save its text in the workspace and cite that.",
                "a.md:9: the source `../outside.txt` is outside the workspace."
                " Copy it in and cite the copy.",
                "a.md:13: the source `out/a.txt` is outside the workspace."
                " Copy it in and cite the copy.",
                "a.md:17: the source `missing.txt` isn't there: there is no missing.txt.",
                "a.md:21: the source `SRC.txt` is spelled differently from src.txt."
                " Capitals count on some computers.",
                "a.md:25: this quote names its own file as its source."
                " Name the text that it comes from.",
                "a.md:29: this quote names its own file as its source."
                " Name the text that it comes from.",
                "a.md:33: the source scan.pdf can't be read as text."
                " Save its text beside it and cite that.",
                "a.md:37: the source hasnul.txt can't be read as text."
                " Save its text beside it and cite that.",
                "a.md:41: the source dir can't be read:"
                " this isn't an ordinary file, so it wasn't read.",
                "a.md:45: the source . can't be read:"
                " this isn't an ordinary file, so it wasn't read.",
            ],
        )

    def test_source_order_and_paths(self) -> None:
        """FSD-005.9, R5.02: Ignored, long and big ones."""
        with git_repository() as folder:
            write_files(
                folder,
                {
                    ".gitignore": "secret.txt\n",
                    "secret.txt": "Private words\n",
                    "a.md": "> Private words\n>\n> [s](secret.txt)\n",
                },
            )
            blocked = run_main(verify_quotes, folder)
            self.assertEqual(blocked.code, 1)
            self.assertIn(
                "the source secret.txt is a file that git ignores, so it wasn't read."
                " Add --include-ignored to check it.",
                blocked.output,
            )
            allowed = run_main(verify_quotes, folder, "--include-ignored")
            self.assertEqual(allowed.code, 0)
        long_name = "x" * 85 + ".txt"
        long_file = "file:///" + "a" * 73
        long_web = "https://example.com/" + "a" * 61
        found = self.find(
            {
                "a.md": (
                    f"> words\n>\n> [s]({long_name})\n\n"
                    f"> words\n>\n> [f]({long_file})\n\n"
                    f"> words\n>\n> [w]({long_web})\n"
                )
            }
        )
        self.assertIn(f"the source `{'x' * 77}...` isn't there", found[0])
        self.assertIn(f"the source `{long_file[:77]}...` only works", found[1])
        self.assertIn(f"the source `{long_web[:77]}...` is a web page", found[2])
        # Unreadable Markdown file is a read finding.
        (self.folder / "bad.md").write_bytes(b"\xff\xfe")
        result = self.check({"ok.txt": "hi\n", "ok.md": "> hi\n>\n> [s](ok.txt)\n"})
        self.assertEqual(result.code, 1)
        self.assertIn("bad.md: this file isn't UTF-8 text.", result.output)
        # Source over 10 MB fails with B10.
        big = self.folder / "big.txt"
        big.write_bytes(b"a" * (common.BIGGEST_TEXT + 1))
        found = self.find({"z.md": "> a\n>\n> [b](big.txt)\n"})
        self.assertTrue(any("the source big.txt can't be read:" in line for line in found))
        # Empty source without line numbers fails as D5.
        with tempfile.TemporaryDirectory() as fresh:
            write_files(
                Path(fresh),
                {"empty.txt": "", "e.md": "> hello\n>\n> [e](empty.txt)\n"},
            )
            empty_res = run_main(verify_quotes, fresh)
        self.assertEqual(empty_res.code, 1)
        self.assertEqual(
            empty_res.output.splitlines()[0],
            "e.md:1: `hello` isn't in empty.txt.",
        )

    def test_captions_are_read_without_their_times(self) -> None:
        """FSD-005.12, R5.01: Times and tags don't count."""
        files = {
            "talk.vtt": (
                "intro\n"
                "00:00:00.000 --> 00:00:02.000\n"
                "<v Mira>Hello <i>world</i></v>\n"
                "\n"
                "2\n"
                "00:00:03.000 --> 00:00:05.000\n"
                "42\n"
            ),
            "talk.SRT": (
                "1\n"
                "00:00:01,000 --> 00:00:04,000\n"
                "{\\an8}One <00:00:02.000><c>two</c>\n"
                "a < b > c\n"
            ),
            "a.md": (
                "> Hello world\n>\n> [1](talk.vtt#L1-L3)\n\n"
                "> 42\n>\n> [2](talk.vtt#L5-L7)\n\n"
                "> One two a < b > c\n>\n> [3](talk.SRT#L1-L4)\n"
            ),
            "bad.md": "> 00:00:00.000\n>\n> [1](talk.vtt#L2)\n",
        }
        found = self.find(files)
        self.assertEqual(len(found), 1)
        self.assertTrue(found[0].startswith("bad.md:1: "))


class FlagsAndOutput(QuoteTest):
    """CLI flags, empty checks, JSON output, and speed."""

    def test_one_file_can_be_checked_alone(self) -> None:
        """FSD-005.11, R5.01: Only this file is checked."""
        with git_repository() as folder:
            write_files(
                folder,
                {
                    ".gitignore": "private.md\n",
                    "private.md": "> Secret\n>\n> [s](src.txt)\n",
                    "draft.md": "> Unsourced draft quote\n",
                    "other.md": "> Broken\n>\n> [s](missing.txt)\n",
                    "templates/tpl.md": "> Real words\n>\n> [s](../src.txt)\n",
                    "notes.txt": "plain text\n",
                    "src.txt": "Real words\n",
                    "sub/x.md": "",
                },
            )
            # The broken quote in other.md doesn't count.
            one = run_main(verify_quotes, folder, "--file", "./draft.md", "--file", "draft.md")
            self.assertEqual(one.code, 1)
            self.assertIn("draft.md:1: this quote doesn't say where it's from.", one.output)
            self.assertIn("1 finding. Checked 0 quotes, 1 file.", one.output)
            # A path is written the way this computer writes it.
            path = str(Path("templates", "tpl.md"))
            self.assertEqual(run_main(verify_quotes, folder, "--file", path).code, 0)
            two = run_main(verify_quotes, folder, "--file", "other.md", "--file", "draft.md")
            self.assertLess(two.output.index("draft.md:1"), two.output.index("other.md:1"))
            # Template file can be named without --include-templates.
            tpl = run_main(verify_quotes, folder, "--file", "templates/tpl.md")
            self.assertEqual(tpl.code, 0)
            # Wrong uses exit with code 2 and nothing on stdout.
            errors = {
                "gone.md": "--file gone.md: there is no such file in the workspace",
                "sub": "--file sub: there is no such file in the workspace",
                "DRAFT.MD": "--file DRAFT.MD: there is no such file in the workspace",
                "": "--file : there is no such file in the workspace",
                ".": "--file .: there is no such file in the workspace",
                "draft.md/": "--file draft.md/: there is no such file in the workspace",
                "/draft.md": "--file /draft.md: there is no such file in the workspace",
                "../out.md": "--file ../out.md: there is no such file in the workspace",
                "notes.txt": "--file notes.txt: this isn't a Markdown file",
                "private.md": (
                    "--file private.md: git ignores this file. Add --include-ignored to check it"
                ),
            }
            for target, expected in errors.items():
                with self.subTest(target):
                    res = run_main(verify_quotes, folder, "--file", target)
                    self.assertEqual((res.code, res.output), (2, ""))
                    self.assertIn(expected, res.errors)

    def test_no_quotes_is_a_failure(self) -> None:
        """FSD-005.14, R2.02: Nothing checked is a failure."""
        empty = self.check({})
        self.assertEqual(empty.code, 1)
        self.assertIn("no Markdown files, so nothing was checked", empty.errors)
        allowed = self.check({}, "--allow-empty")
        self.assertEqual(allowed.code, 0)
        no_quotes = self.check({"draft.md": "> Just words\n"})
        self.assertEqual(no_quotes.code, 1)
        self.assertIn("no quotes with a source, so nothing was checked", no_quotes.errors)
        self.assertIn("Not checked: 1 quote without a source.", no_quotes.output)

    def test_json_output_and_notes(self) -> None:
        """FSD-005.14, R2.02: JSON counts them too."""
        files = {
            "draft.md": "> One\n\n> Two\n",
            "ok.md": "> Real\n>\n> [s](s.txt)\n",
            "s.txt": "Real\n",
        }
        result = self.check(files, "--json")
        self.assertEqual(result.code, 0)
        data = json.loads(result.output)
        self.assertEqual(data["tool"], "verify_quotes")
        self.assertEqual(list(data["checked"].keys()), ["quotes", "files"])
        self.assertEqual(data["checked"], {"quotes": 1, "files": 2})
        self.assertEqual(data["not_checked"], {"no_source": 2})
        with tempfile.TemporaryDirectory() as fresh:
            text_res = run_main(verify_quotes, fresh)
        self.assertNotIn("Not checked:", text_res.output)

    def test_ten_megabyte_source_is_fast(self) -> None:
        """FSD-005.2, R2.08: 10 MB in under 10 seconds."""
        chunk = "plain filler words on this line\n"
        repeats = (10 * 1024 * 1024 - 200) // len(chunk)
        content = chunk * repeats + "Unique closing phrase at the very end.\n"
        files = {
            "big.txt": content,
            "note.md": "> Unique closing phrase at the very end.\n>\n> [b](big.txt)\n",
        }
        write_files(self.folder, files)
        start = time.process_time()
        result = run_main(verify_quotes, self.folder)
        elapsed = time.process_time() - start
        self.assertEqual(result.code, 0)
        self.assertLess(elapsed, 10.0)

    def test_many_quotes_from_one_source_are_fast(self) -> None:
        """R2.08: The source is made ready once, not for each quote."""
        quote = "> La fin arrive\n>\n> [s](s.txt)\n\n"
        files = {"s.txt": "Une phrase très ordinaire.\n" * 20_000 + "La fin arrive.\n"}
        start = time.process_time()
        result = self.check({**files, "a.md": quote * 200})
        self.assertEqual(result.output, "0 findings. Checked 200 quotes, 1 file.\n")
        self.assertLess(time.process_time() - start, 5)

    def test_odd_files_are_fast(self) -> None:
        """FSD-002.19, R2.08: Odd files take under 1 second."""
        write_files(self.folder, {"s.txt": "a" * 60_000 + "\n", "t.txt": "a b " * 15_000 + "\n"})
        for page in (
            "> " * 30_000,
            "[" * 60_000,
            "- " * 30_000,
            "<a " * 20_000,
            f"> {'a' * 30_000}\n>\n> [l](s.txt)",
            f"> {'a b ' * 15_000}c\n>\n> [l](t.txt)",
            f"> {'a-' * 30_000}\n>\n> [l](t.txt)",
        ):
            with self.subTest(page[:8]):
                write_files(self.folder, {"a.md": page + "\n"})
                start = time.process_time()
                run_main(verify_quotes, self.folder)
                self.assertLess(time.process_time() - start, 1)


if __name__ == "__main__":
    unittest.main()
