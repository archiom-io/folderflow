"""Tests for the link checker (FSD-003)."""

import json
import tempfile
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
    run_main,
    write_files,
)

check_links = load_script("skills/folderflow/scripts/check_links.py")
common = load_script("skills/folderflow/scripts/_common.py")
FIXTURE = ROOT / "tests/fixtures/links"


def find_targets(text: str) -> list[str]:
    """Return where the links in a text lead, in their order."""
    return [link.target for link in common.read_page(text).links]


class LinkTest(unittest.TestCase):
    """A test with a small workspace of its own."""

    def setUp(self) -> None:
        """Make an empty folder."""
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name).resolve()

    def check(self, files: dict[str, str], *arguments: str) -> Result:
        """Write some files, and run the tool on the folder."""
        write_files(self.folder, files)
        return run_main(check_links, self.folder, *arguments)

    def find(self, files: dict[str, str]) -> list[str]:
        """Write some files, and return the lines with findings."""
        result = self.check(files)
        findings, line, _ = result.output.rpartition("\n\n")
        self.assertEqual(result.code, 1 if line else 0)
        return findings.splitlines()


class Reading(LinkTest):
    """What counts as a link."""

    def test_every_kind_of_link_is_found(self) -> None:
        """FSD-003.1, R3.01: All kinds, in every Markdown file."""
        samples = {
            "[a](b.md)": ["b.md"],
            "[a](b.md \"Title\") [a](c.md 'Title') [a](d.md (Title))": ["b.md", "c.md", "d.md"],
            "[a](<b c.md>) [a](b_(c).md) [a]( b.md )": ["b c.md", "b_(c).md", "b.md"],
            "![a](b.png) [![a](b.png)](c.md)": ["b.png", "b.png", "c.md"],
            "[a][B  c] [b C][] [B c]\n\n[b c]: d.md 'Title'": ["d.md"] * 3,
            "[a]\n\n[a]: <b c.md>\n[a]: d.md": ["b c.md"],
            "[a\nb](c.md) [a [b] c](d.md)": ["c.md", "d.md"],
            "<https://example.com/> <sam@example.com>": [
                "https://example.com/",
                "sam@example.com",
            ],
            "<a class=x\n href='b.md'>b</a> <IMG SRC=c.png>": ["b.md", "c.png"],
            "[a](b\\_c.md) [a](b&amp;c.md)": ["b_c.md", "b&c.md"],
            "\\[a](b.md) [a] (b.md) [ ] text[^1] <b>": [],
        }
        for text, targets in samples.items():
            with self.subTest(text):
                self.assertEqual(find_targets(text), targets)
        result = run_main(check_links, FIXTURE)
        self.assertEqual(result.code, 0)
        self.assertIn("0 findings. Checked 5 files, 17 links.\n", result.output)
        self.assertEqual(len(self.find({"a.md": "[a](x.md)", "b/C.MD": "[a](x.md)"})), 2)

    def test_unusual_links_are_read_as_on_github(self) -> None:
        """FSD-003.1, R3.01: With titles, brackets and definitions."""
        samples = {
            # Titles
            "[a](b.md 'it\\'s') [a](c.md \"x\ny\")": ["b.md", "c.md"],
            '[a](b.md \'c) [a](d.md "e" f) [a](g.md (h(i))': [],
            '[a](b.md"c")': ['b.md"c"'],
            # Targets
            "[a](b\\)c.md) [a](<b\\>c.md>) [a](\nb.md\n)": ["b)c.md", "b>c.md", "b.md"],
            "[a](b c.md) [a](<b\nc.md>) [a](b(c.md)": [],
            f"[a]({'(' * 32}b{')' * 32})": [f"{'(' * 32}b{')' * 32}"],
            f"[a]({'(' * 33}b{')' * 33})": [],
            "[a](b\\c.md) [a](&eacute;.md)": ["b\\c.md", "\u00e9.md"],
            # Brackets
            "[a [b](c.md) d](e.md)": ["c.md"],
            "[a ![b](c.png) d](e.md)": ["c.png", "e.md"],
            "[a](b.md)[c](d.md) ] [ [e](f.md)": ["b.md", "d.md", "f.md"],
            "![a [b](c.md) d](e.png)": ["c.md", "e.png"],
            "!\\[a](b.md) !text [a\\]](c.md)": ["c.md"],
            # Definitions
            "[a]: b.md\n[c]: d.md 'Title'\n[e]:\n  f.md\n  'Title'\n[a] [c] [e]": [
                "b.md",
                "d.md",
                "f.md",
            ],
            "[a]: b.md 'no' title\n\n[a]": [],
            "[a]: b.md\n'no' title [a]": ["b.md"],
            "text\n[a]: b.md\n\n[a]": [],
            "# [a]\n\n> [a]: b.md": ["b.md"],
            "[a]: <>\n\n[a]": [""],
            # HTML
            "<a href = b.md> <a href='c.md'/> <a href=\"d.md\" href=e.md>": [
                "b.md",
                "c.md",
                "d.md",
            ],
            "<a href='b.md> <a'x' href=c.md> <a hr=ef=d.md> < a href=e.md> <a href=>": [],
            "a < b [c](d.md) <!-- [e](f.md) --> [g](h.md)": ["d.md", "h.md"],
            "a <!-- b [c](d.md) <!-- [e](f.md)": ["d.md", "f.md"],
        }
        for text, targets in samples.items():
            with self.subTest(text):
                links = common.read_page(text).links
                self.assertEqual(sorted(link.target for link in links), sorted(targets))

    def test_no_link_goes_across_two_blocks(self) -> None:
        """FSD-003.2, R3.02: Nor does `code` that was never closed."""
        between = ["\n\n", "\n# b\n", "\n---\n", "\n***\n", "\n- - -\n", "\n===\n", "\n- "]
        between += ["\n> ", "\n1. ", "\n\n| a | b |\n|:-:|---|\n| c | ", " | `d` |\n| "]
        for piece in between[:-1]:
            with self.subTest(piece):
                self.assertEqual(find_targets(f"`a{piece}[b](c.md)` d"), ["c.md"])
        for piece in ("\n", "\n    ", "\n#b ", "\n--b ", "\n****b ", "\n| b\n|"):
            with self.subTest(piece):
                self.assertEqual(find_targets(f"`a{piece}[b](c.md)` d"), [])
        table = "| `a | b |\n|---|---|\n| [c](d.md) | ` |\n\n`| [e](f.md)`"
        self.assertEqual(find_targets(table), ["d.md"])
        table = "| a | b |\n|---|---|\n| `c | d |\n| [e](f.md) | ` |\n| [g](h.md) | i |"
        self.assertEqual(find_targets(table), ["f.md", "h.md"])
        no_table = "| `a | b |\n|---|\n| [c](d.md) | ` |"
        self.assertEqual(find_targets(no_table), [])
        self.assertEqual(find_targets("| a |\n|---|\n| [b\\|c](d\\|e.md) |"), ["d|e.md"])

    def test_line_numbers_are_right(self) -> None:
        """FSD-003.6: Also after a header and after definitions."""
        text = "---\na: b\n---\n[x]: y.md\n[z]:\n y.md 'Title'\ntext\n[a](b.md)\n\n[c\nd](e.md)\n"
        lines = [(link.target, link.line) for link in common.read_page(text).links]
        self.assertEqual(lines, [("b.md", 8), ("e.md", 10)])

    def test_links_in_headings_tables_lists_and_quotes(self) -> None:
        """FSD-003.2, R3.02: Wherever it stands, with its line."""
        text = """# A [link](1.md)

An [underlined](2.md) one
===

- In a [list](3.md)
  1. and a [second](4.md) one
- [x] A [task](5.md)

> In a [quote](6.md)
> > and [another](7.md)

| A [table](8.md) | b |
|---|---|
| `|` [cell](9.md) | [r]: 10.md |

*In [bold](11.md)*
"""
        links = common.read_page(text).links
        found = {link.target: link.line for link in links}
        lines = {"1.md": 1, "2.md": 3, "3.md": 6, "4.md": 7, "5.md": 8, "6.md": 10}
        lines |= {"7.md": 11, "8.md": 13, "9.md": 15, "11.md": 17}
        self.assertEqual(found, lines)

    def test_code_of_any_fence_length_is_ignored(self) -> None:
        """FSD-003.3, R3.02: A shorter fence doesn't end it."""
        for fence in ("```", "~~~", "`````", "~~~~"):
            shorter = fence[:-1]
            other = "~~~~~~" if fence[0] == "`" else "``````"
            code = f"[a](x.md)\n{shorter}\n{other}\n[a](x.md)"
            text = f"{fence} md\n{code}\n{fence}{fence[0]}\n[a](b.md)"
            with self.subTest(fence):
                self.assertEqual(find_targets(text), ["b.md"])
        for text in ("`[a](x.md)`", "``[a](x.md) ` ``", "`a\n[a](x.md)`"):
            with self.subTest(text):
                self.assertEqual(find_targets(f"{text} [a](b.md)"), ["b.md"])
        self.assertEqual(find_targets("`[a](b.md) ```c`` d"), ["b.md"])

    def test_code_ends_with_its_list_item(self) -> None:
        """FSD-003.3, R3.02: Or with its quote, as on GitHub."""
        for text in (
            "- a\n  ```\n  [a](x.md)\n\n[a](b.md)",
            "1. ```\n   [a](x.md)\n2. [a](b.md)",
            "> ```\n> [a](x.md)\n[a](b.md)",
            "- a\n  1. ```\n     [a](x.md)\n  2. [a](b.md)",
            "- a\n  > ```\n  > [a](x.md)\n\n[a](b.md)",
        ):
            with self.subTest(text):
                page = common.read_page(text)
                self.assertEqual([link.target for link in page.links], ["b.md"])
                self.assertEqual(page.problems, [])

    def test_comments_and_headers_are_ignored(self) -> None:
        """FSD-003.3, R3.02: They aren't part of the text."""
        for text in (
            "---\nnote: '[a](x.md)'\n---\n[a](b.md)",
            "<!-- [a](x.md) -->\n[a](b.md)",
            "<!--\n[a](x.md)\n\n[a](x.md)\n-->\n[a](b.md)",
            "text <!-- [a](x.md)\n[a](x.md) --> [a](b.md)",
        ):
            with self.subTest(text):
                self.assertEqual(find_targets(text), ["b.md"])

    def test_a_code_block_without_an_end_is_a_finding(self) -> None:
        """FSD-003.4, R3.02: Nothing after it can be checked."""
        ending = "starts here and never ends, so nothing after it can be checked."
        files = {"a.md": "# A\n\n```\n[a](x.md)\n", "b.md": "<!-- a\n[a](x.md)\n"}
        files |= {"c.md": "```\n[a](x.md)\n```\n<!-- a -->\n"}
        self.assertEqual(
            self.find(files), [f"a.md:3: a code block {ending}", f"b.md:1: a comment {ending}"]
        )


class Following(LinkTest):
    """Where a link leads."""

    def test_links_start_from_their_own_file(self) -> None:
        """FSD-003.5, R3.01: Or from the top, if they start with /."""
        files = {"kit/voice.md": "", "flow/a.md": "[1](../kit/voice.md) [2](/kit/voice.md)"}
        files |= {"kit/b.md": "[1](voice.md) [2](./voice.md?raw=1) [3](..) [4](/)"}
        self.assertEqual(self.find(files), [])
        found = self.find({"flow/a.md": "[1](kit/voice.md)"})
        message = "`kit/voice.md` leads to nothing: there is no flow/kit/voice.md."
        self.assertEqual(found, [f"flow/a.md:1: {message}"])

    def test_names_with_spaces_and_other_scripts(self) -> None:
        """FSD-003.5, R2.06: Codes stand for their character."""
        links = (
            "[a](<Café Zoë.md>) [a](Caf%C3%A9%20Zoë.md) [a](%E4%BB%B7%E6%A0%BC.md) [a](100%.md)"
        )
        files = {"a.md": links, "Café Zoë.md": "", "价格.md": "", "100%.md": ""}
        self.assertEqual(self.find(files), [])

    def test_a_missing_file_is_a_finding(self) -> None:
        """FSD-003.6, R3.01: With its line, and where it should be."""
        files = {"kit/voice.md": "# Voice\n\nThe [tone](rules/tone.md)\n"}
        message = "`rules/tone.md` leads to nothing: there is no kit/rules/tone.md."
        self.assertEqual(self.find(files), [f"kit/voice.md:3: {message}"])
        # A name with a slash at its end has to be a folder.
        self.assertEqual(len(self.find({"kit/voice.md": "[a](voice.md/) [b](voice.md/c)"})), 2)

    def test_long_and_folder_links_are_shown_well(self) -> None:
        """FSD-003.6, R3.01: A long link is cut to 80 characters."""
        long = f"{'x' * 77}.md"
        found = self.find({"a.md": f"[1]({long})\n[2](y{long})\n[3](kit/)\n"})
        self.assertIn(f"`{long}` leads", found[0])
        self.assertIn(f"`y{'x' * 76}...` leads", found[1])
        self.assertEqual(found[2], "a.md:3: `kit/` leads to nothing: there is no kit/.")

    def test_a_present_file_passes(self) -> None:
        """FSD-003.6, R3.01: Any kind of file, and folders too."""
        files = {"a.md": "[1](b.csv) [2](kit) [3](kit/) [4](kit/.x)", "b.csv": "", "kit/.x": ""}
        self.assertEqual(
            self.check(files), Result(0, "0 findings. Checked 1 file, 4 links.\n", "")
        )

    def test_capitals_have_to_match(self) -> None:
        """FSD-003.7, R3.01: Even where the computer doesn't care."""
        files = {"a.md": "[1](Kit/voice.md) [2](kit/ÉTÉ.md)", "kit/voice.md": "", "kit/été.md": ""}
        ending = "Capitals count on some computers."
        self.assertEqual(
            self.find(files),
            [
                f"a.md:1: `Kit/voice.md` is spelled differently from kit/voice.md. {ending}",
                f"a.md:1: `kit/ÉTÉ.md` is spelled differently from kit/été.md. {ending}",
            ],
        )

    def test_links_that_leave_the_workspace_are_findings(self) -> None:
        """FSD-003.8, R2.08: The tool doesn't look what's there."""
        outside = "leads outside the workspace. Copy the file in, or link to a web page."
        local = "only works on one computer. Use a path from this file."
        samples = {
            "../offer.md": outside,
            "/../offer.md": outside,
            "kit/%2E%2E/../offer.md": outside,
            "file:///home/kai/voice.md": local,
            "C:/voice.md": local,
            "<c:\\voice.md>": local,
        }
        for target, message in samples.items():
            with self.subTest(target):
                shown = target.strip("<>")
                found = self.find({"a.md": f"[a]({target})"})
                self.assertEqual(found, [f"a.md:1: `{shown}` {message}"])

    def test_sections_follow_github(self) -> None:
        """FSD-003.9, R3.01: Section names are made as GitHub does."""
        joined = "\u0645\u0631\u0627\u0645\u200c\u0646\u0627\u0645\u0647"  # Persian
        text = """# What's new?
## A `code_part` & **more**
## Same
## Same
## [Linked](x.md) ![logo](x.png) [![a][b]](x.md)
## Größe 价格 ที่
Under *line*
---
- ## In a list
> ### In a quote ###
<a name="old-name"></a> <h2 id="Own">Title</h2>
"""
        sections = common.find_sections(common.read_page(text))
        expected = {"whats-new", "a-code_part--more", "same", "same-1", "linked--"}
        expected |= {"größe-价格-ที่", "under-line", "in-a-list", "in-a-quote", "old-name", "Own"}
        self.assertEqual(sections, expected)
        sections = common.find_sections(common.read_page(f"# Ⅱ. {joined}, 2½ 🎉\n"))
        self.assertEqual(sections, {f"ⅱ-{joined}-2-"})

    def test_what_counts_as_a_heading(self) -> None:
        """FSD-003.9, R3.01: Its marks need a space after them."""
        text = """#No
####### No
    # No
###### Six
   # Three #
## C#
#
Word
=
| Cell
---

---
- Item
---
"""
        headings = [(h.level, h.text) for h in common.read_page(text).headings]
        expected = [(6, "Six"), (1, "Three"), (2, "C#"), (1, ""), (1, "Word")]
        self.assertEqual(headings, expected)

    def test_a_missing_section_is_a_finding(self) -> None:
        """FSD-003.9, R3.01: In this file, or in another one."""
        files = {"a.md": "# Home\n[1](#home) [2](#away) [3](kit/voice.md#tone)\n"}
        files |= {"kit/voice.md": "# Voice\n\n```\n# Tone\n```\n"}
        ending = "leads to a section that isn't there:"
        self.assertEqual(
            self.find(files),
            [
                f"a.md:2: `#away` {ending} a.md has no heading for `#away`.",
                f"a.md:2: `kit/voice.md#tone` {ending} kit/voice.md has no heading for `#tone`.",
            ],
        )

    def test_sections_in_a_skipped_folder_are_checked(self) -> None:
        """FSD-003.9: A template can be linked to, like any file."""
        files = {"a.md": "[1](templates/b.md#good) [2](templates/b.md#gone)"}
        found = self.find({**files, "templates/b.md": "# Good\n\n[3](nowhere.md)\n"})
        self.assertEqual(len(found), 1)
        self.assertIn("has no heading for `#gone`", found[0])

    def test_line_numbers_have_to_exist(self) -> None:
        """FSD-003.10, R3.01: Every line up to the last one."""
        files = {"lee.txt": "1\n2\n3\n", "open.txt": "1\n2", "empty.txt": ""}
        fine = "[1](lee.txt#L1) [2](lee.txt#L2-L3) [3](open.txt#L2)"
        self.assertEqual(self.find({**files, "a.md": fine}), [])
        wrong = "[1](lee.txt#L4)\n[2](lee.txt#L2-L9)\n[3](lee.txt#L3-L2)\n[4](empty.txt#L1)\n"
        self.assertEqual(
            self.find({"a.md": f"{wrong}[5](lee.txt#L0)"}),
            [
                "a.md:1: `lee.txt#L4` goes past the end: lee.txt has 3 lines.",
                "a.md:2: `lee.txt#L2-L9` goes past the end: lee.txt has 3 lines.",
                "a.md:3: `#L3-L2` isn't a range of lines: the first line comes first,"
                " as in `#L12-L14`.",
                "a.md:4: `empty.txt#L1` goes past the end: empty.txt has 0 lines.",
                "a.md:5: `#L0` isn't a range of lines: the first line comes first,"
                " as in `#L12-L14`.",
            ],
        )

    def test_other_endings_check_only_the_file(self) -> None:
        """FSD-003.10, R3.01: Such as a page of a PDF."""
        (self.folder / "scan.pdf").write_bytes(b"\xff\x00")
        self.assertEqual(self.find({"a.md": "[1](scan.pdf#page=3) [2](scan.pdf#)"}), [])
        self.assertEqual(len(self.find({"a.md": "[1](gone.pdf#page=3)"})), 1)
        found = self.find({"a.md": "[1](scan.pdf#L3)"})
        self.assertEqual(found, ["scan.pdf: this file isn't UTF-8 text. Save it again as UTF-8."])

    def test_empty_and_undefined_links_are_findings(self) -> None:
        """FSD-003.11, R3.01: They lead nowhere."""
        empty = "this link is empty. Say where it leads, or remove it."
        nowhere = "there is no line that starts with `[voice]:`, so this link leads nowhere."
        text = '[a]()\n[a](<>)\n<a href="">a</a>\n[a][voice]\n[voice][]\n[voice] [^1]\n'
        self.assertEqual(
            self.find({"a.md": text}),
            [f"a.md:{line}: {empty}" for line in (1, 2, 3)]
            + [f"a.md:{line}: {nowhere}" for line in (4, 5)],
        )

    def test_unchecked_links_are_counted(self) -> None:
        """FSD-003.12, R2.02: Every kind is named and counted."""
        with tempfile.TemporaryDirectory() as outside, git_repository() as folder:
            links = "[1](https://example.com) [2](mailto:sam@example.com) <sam@example.com>\n"
            links += "[4](media/film.mp4) [5](media/) [6](gone/x.tmp) [7](out/a.md) [[A note]]\n"
            write_files(folder, {"a.md": links, ".gitignore": "media/\n*.tmp\n"})
            make_shortcut(folder / "out", Path(outside))
            result = run_main(check_links, folder)
            # The same whether the ignored files are there or not.
            write_files(folder, {"media/film.mp4": ""})
            again = run_main(check_links, folder, "--json")
        self.assertEqual(result.code, 0)
        self.assertEqual(
            result.output.splitlines()[:5],
            [
                "0 findings. Checked 1 file, 0 links.",
                "Not checked: 3 web links. The tools never use the network.",
                "Not checked: 3 links to files that git ignores.",
                "Not checked: 1 link through a shortcut that leads outside the workspace.",
                "Not checked: 1 link written as [[name]]. Only some apps understand it.",
            ],
        )
        counts = {"web": 3, "ignored": 3, "shortcut": 1, "name": 1}
        self.assertEqual(json.loads(again.output)["not_checked"], counts)

    def test_a_shortcut_inside_is_followed(self) -> None:
        """FSD-003.6, FSD-003.12: The file behind it has to be there."""
        write_files(self.folder, {"kit/voice.md": "# Voice\n"})
        make_shortcut(self.folder / "now", self.folder / "kit")
        make_shortcut(self.folder / "old", self.folder / "gone")
        found = self.find({"a.md": "[1](now/voice.md#voice) [2](now/x.md) [3](old/x.md)"})
        self.assertEqual([line.split("`")[1] for line in found], ["now/x.md", "old/x.md"])


class Briefs(LinkTest):
    """What a stage reads."""

    def write_brief(self, reads: str, writes: str) -> str:
        """Return the text of a brief."""
        return f"# Stage\n\n## Reads\n\n{reads}\n\n## Writes\n\n{writes}\n"

    def test_a_brief_reads_only_what_is_there(self) -> None:
        """FSD-003.13, R3.01: Inputs, or what came before."""
        idea = self.write_brief("- `inputs/`: notes", "- `01-idea/idea.md`\n- `01-idea/shots/`")
        reads = "- `01-idea/idea.md`, by `Kai`\n- `inputs/talk.txt`\n- `01-idea/shots/a.png`\n"
        reads += (
            "- [`kit/voice.md`](../../kit/voice.md)\n- `01-idea/`\n\n### More\n\nNot `a/b.md`."
        )
        script = self.write_brief(reads, "- `02-script/script.md`")
        files = {"flow/01-idea/BRIEF.md": idea, "flow/02-script/BRIEF.md": script}
        self.assertEqual(self.find({**files, "kit/voice.md": ""}), [])

    def test_only_the_lists_of_a_section_count(self) -> None:
        """FSD-003.13: An item goes on until something else starts."""
        text = """# Stage
- 0
## Reads
Before
- 1
goes on

  and on
* 2

After
### More
- 3
Text
### End
Text
## Writes
- 4
"""
        items = common.read_list(common.read_page(text), "reads")
        self.assertEqual(items, [(5, "1\ngoes on\nand on"), (9, "2"), (13, "3\nText")])

    def test_a_brief_that_reads_ahead_is_a_finding(self) -> None:
        """FSD-003.13, R3.01: Nothing would be there yet."""
        idea = self.write_brief("- `inputs/`", "- `01-idea/idea.md`")
        reads = (
            "- `03-edit/plan.md`\n- `02-script/script.md`\n- `01-idea/ideas.md`\n- `kit/voice.md`"
        )
        script = self.write_brief(reads, "- `02-script/script.md`")
        edit = self.write_brief("- `02-script/script.md`", "- `03-edit/plan.md`")
        files = {"flow/01-idea/BRIEF.md": idea, "flow/02-script/BRIEF.md": script}
        # Another flow doesn't count.
        files |= {
            "flow/03-edit/BRIEF.md": edit,
            "b/01-x/BRIEF.md": self.write_brief("", "- `kit/`"),
        }
        place = "flow/02-script/BRIEF.md"
        later = "is written by this stage or a later one, so it isn't there yet."
        self.assertEqual(
            self.find(files),
            [
                f"{place}:5: `03-edit/plan.md` {later}",
                f"{place}:6: `02-script/script.md` {later}",
                f"{place}:7: `01-idea/ideas.md` isn't something that 01-idea writes."
                ' Name a file from its "Writes" section.',
                f"{place}:8: no earlier stage writes `kit/voice.md`."
                " If the file stays the same from run to run, link to it instead.",
            ],
        )
        rules = {
            finding["rule"] for finding in json.loads(self.check({}, "--json").output)["findings"]
        }
        self.assertEqual(rules, {"path"})

    def test_a_brief_names_whole_files_and_folders(self) -> None:
        """FSD-003.13, R3.01: The start of a file's name isn't it."""
        idea = self.write_brief("- `inputs/`", "- `01-idea/a.md`\n- `01-idea/shots/`")
        script = self.write_brief("- `01-idea/a.md.old`\n- `01-idea/shot`", "- `02-script/b.md`")
        files = {"flow/01-idea/BRIEF.md": idea, "flow/02-script/BRIEF.md": script}
        # These two aren't the brief of a stage.
        files |= {"kit/BRIEF.md": script, "flow/02-script/notes.md": script}
        places = [line.partition(": ")[0] for line in self.find(files)]
        self.assertEqual(places, ["flow/02-script/BRIEF.md:5", "flow/02-script/BRIEF.md:6"])


class Graph(LinkTest):
    """The link graph."""

    def test_graph_has_every_file_and_link(self) -> None:
        """FSD-003.14, R3.03: In the documented form."""
        text = "[all](kit/é.md#a) [1](x.md) [2](Kit/é.md)\n[3](https://example.com) ![](.git/x)\n"
        files = {"a.md": text, "kit/é.md": "# A\n", "b.csv": "1,2\n"}
        result = self.check(files, "--graph", "links.json")
        self.assertIn("Note: wrote links.json, with 5 links.", result.output)
        content = (self.folder / "links.json").read_text(encoding="utf-8")
        self.assertIn('"kit/é.md"', content)
        graph = json.loads(content)
        self.assertEqual((graph["tool"], graph["format"]), ("check_links", 1))
        sizes = [{"path": "a.md", "bytes": len(text.encode())}, {"path": "b.csv", "bytes": 4}]
        self.assertEqual(graph["files"], [*sizes, {"path": "kit/é.md", "bytes": 4}])
        first = {"from": "a.md", "line": 1, "text": "all", "target": "kit/é.md#a"}
        first |= {"leads_to": "kit/é.md", "section": "a", "state": "ok"}
        self.assertEqual(graph["links"][0], first)
        states = [link["state"] for link in graph["links"]]
        self.assertEqual(states, ["ok", "broken", "broken", "web", "not checked"])
        # Once more, and the file itself changes nothing.
        self.check({}, "--graph", "links.json")
        self.assertEqual((self.folder / "links.json").read_text(encoding="utf-8"), content)

    def test_graph_stays_inside_and_replaces_only_its_own(self) -> None:
        """FSD-003.14, R3.03: It never costs anyone a file."""
        write_files(self.folder, {"a.md": "# A\n", "notes.json": "{}", ".git/x": "", "kit/x": ""})
        samples = {
            "../links.json": "the file has to be inside the workspace",
            ".": "the file has to be inside the workspace",
            "notes.json": "this file exists, and check_links didn't make it",
            "kit": "this file exists, and check_links didn't make it",
            ".git/links.json": "this folder belongs to git",
            "gone/links.json": "there is no such folder to write it in",
        }
        for name, message in samples.items():
            with self.subTest(name):
                result = self.check({}, "--graph", name)
                self.assertEqual((result.code, result.output), (2, ""))
                self.assertIn(f"error: --graph {name}: {message}\n", result.errors)
        self.assertEqual((self.folder / "notes.json").read_text(encoding="utf-8"), "{}")
        with mock.patch.object(common.os, "replace", side_effect=PermissionError(13, "Closed")):
            result = self.check({}, "--graph", "links.json")
        self.assertEqual((result.code, result.output), (2, ""))
        self.assertIn("it can't be written: Closed", result.errors)
        self.assertEqual(list_names(self.folder), [".git", "a.md", "kit", "notes.json"])


if __name__ == "__main__":
    unittest.main()
