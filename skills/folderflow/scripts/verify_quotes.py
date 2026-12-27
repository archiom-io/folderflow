"""Check that every quote stands in the source it names (FSD-005).

It reads the Markdown files and the sources their quotes name, and
writes nothing. It never uses the network.
"""

import argparse
import functools
import os
import posixpath
import re
import unicodedata
from typing import NamedTuple
from urllib.parse import unquote

from _common import (
    GAP,
    LABEL,
    Finding,
    Report,
    UnreadableError,
    Workspace,
    build_parser,
    count,
    is_markdown,
    open_workspace,
    print_report,
    read_header,
    read_label,
    read_page,
    read_target,
    run,
    skip_title,
    split_blocks,
    split_quote,
    take_definitions,
    unescape,
)

ONE_COMPUTER = re.compile(r"file:|[A-Za-z]:[\\/]|\\\\", re.IGNORECASE)
WEB = re.compile(r"[A-Za-z][A-Za-z0-9+.-]*:|//")
AUTOLINK = re.compile(r"<([A-Za-z][A-Za-z0-9+.-]{1,31}:[^\s<>]*)>")
LINES = re.compile(r"L([0-9]{1,9})(?:-L([0-9]{1,9}))?")
CALLOUT = re.compile(r"\[![A-Za-z]+\]")
SHORTCUT_LABEL = re.compile(r"(?:[^\[\]\\]|\\.){1,999}", re.DOTALL)
GAP_MARKER = re.compile(r"\[[^\[\]]*\]")
OPEN_LIST_MARK = re.compile(r" {0,3}(?:[-+*]|[0-9]{1,9}[.)])(?:[ \t]+|$)")
ANY_LIST_MARK = re.compile(r"[ \t]*(?:[-+*]|[0-9]{1,9}[.)])(?:[ \t]+|$)")
CAPTION_TIME = re.compile(r"[ \t]*(?:[0-9]+:)?[0-9]{2}:[0-9]{2}[.,][0-9]{3}[ \t]*-->.*")
CAPTION_TAG = re.compile(r"<[A-Za-z/0-9][^<>]*>|\{\\[^}]*\}")
DIGITS_ONLY = re.compile(r"[0-9]+")
WHITESPACE = re.compile(r"[\s\u200b]+")

# Scripts that do not mark word boundaries with spaces (C4e).
SPACELESS_CLASS = (
    "\u0e00-\u0eff"  # Thai and Lao
    "\u1000-\u109f"  # Burmese (Myanmar)
    "\u1780-\u17ff\u19e0-\u19ff"  # Khmer and its symbols
    "\u3000-\u312f"  # CJK punctuation, Hiragana, Katakana, Bopomofo
    "\u31a0-\u31ff"  # Bopomofo extended and Katakana phonetic ext
    "\u3400-\u9fff"  # CJK Unified Ideographs and Extension A
    "\ua9e0-\ua9ff\uaa60-\uaa7f"  # Myanmar extended
    "\uf900-\ufaff"  # CJK Compatibility Ideographs
    "\uff00-\uff0f\uff1a-\uff20\uff3b-\uff40\uff5b-\uff9f"
    "\U0001b000-\U0001b16f"  # Kana supplement and extended
    "\U00020000-\U0002fa1f"  # CJK Extensions B-F and compatibility
    "\U00030000-\U000323af"  # CJK Extensions G-I
)
SPACELESS = re.compile(f"[{SPACELESS_CLASS}]")
SPACE_AROUND_SPACELESS = re.compile(f"(?<=[{SPACELESS_CLASS}]) | (?=[{SPACELESS_CLASS}])")

QUOTE_MARKS_TABLE = str.maketrans(
    {
        "\u201c": '"',
        "\u201d": '"',
        "\u201e": '"',
        "\u201f": '"',
        "\u2018": "'",
        "\u2019": "'",
        "\u201a": "'",
        "\u201b": "'",
    }
)
DASH_TABLE = str.maketrans(
    {
        "\u2010": "-",
        "\u2011": "-",
        "\u2012": "-",
        "\u2013": "-",
        "\u2014": "-",
        "\u2015": "-",
        "\u2212": "-",
    }
)

LINE_HYPHENS = frozenset("-\u2010\u00ad")
SPLIT_HYPHENS = frozenset("-\u2010\u2011\u00ad")
WORD_HYPHENS = frozenset("-\u2010\u2011\u2212")
WORD_JOINERS = frozenset("-\u2010\u2011\u2212'")
NUM_SEPARATORS = frozenset(".,:\uff0e\uff0c\uff1a")
JOIN_WORD_CHARS = frozenset("\u00ad\u200c\u200d")

NO_SOURCE_MESSAGE = "this quote doesn't say where it's from. End it with a link to its source."


class QuoteBlock(NamedTuple):
    """A run of consecutive block quote lines."""

    line: int
    lines: list[str]


class ParsedQuote(NamedTuple):
    """A block quote split into its words and optional source link."""

    line: int
    words: str
    source: str | None


class PreparedText(NamedTuple):
    """Normalized text with original dashes kept for boundaries."""

    display: str
    search: str


class LoadedSource(NamedTuple):
    """The most recently read source file, or why it failed."""

    raw_lines: list[str] | None = None
    line_count: int = 0
    error: str = ""
    is_binary: bool = False


class QuoteVerifier:
    """Checks the quotes of a workspace against their sources."""

    def __init__(self, workspace: Workspace, files: list[str], *, require_all: bool) -> None:
        """Prepare the verifier for the given Markdown files."""
        self.findings: list[Finding] = []
        self.files_read = 0
        self.quotes_checked = 0
        self.no_source = 0
        self._workspace = workspace
        self._files = files
        self._require_all = require_all
        self._last_source: tuple[str, LoadedSource] | None = None

    def run(self) -> None:
        """Read and verify every selected Markdown file."""
        for path in self._files:
            self._check_file(path)

    def _check_file(self, path: str) -> None:
        try:
            text = self._workspace.read(path)
        except UnreadableError as error:
            self.findings.append(Finding("read", path, None, str(error)))
            return
        self.files_read += 1

        header = read_header(text)
        is_note = header.length > 0
        if not is_note and header.problems:
            is_note = True
            line, problem = header.problems[0]
            self.findings.append(Finding("header", path, line, problem))

        page = read_page(text)
        for line, problem in page.problems:
            self.findings.append(Finding("read", path, line, problem))

        definitions: dict[str, str] = {}
        for block in split_blocks(page.lines):
            take_definitions(block, definitions)

        need_source = self._require_all or is_note
        for quote_block in find_quote_blocks(page.lines):
            parsed = parse_quote_block(quote_block, definitions)
            if parsed is None:
                continue
            if parsed.source is None:
                if need_source:
                    self.findings.append(Finding("quote", path, parsed.line, NO_SOURCE_MESSAGE))
                else:
                    self.no_source += 1
                continue
            self.quotes_checked += 1
            problem = self._check_quote(path, parsed.source, parsed.words)
            if problem:
                self.findings.append(Finding("quote", path, parsed.line, problem))

    def _check_quote(self, page: str, target: str, words: str) -> str:
        """Return what's wrong with a quote, or an empty text."""
        address, has_lines, fragment = target.partition("#")
        if ONE_COMPUTER.match(target):
            return (
                f"the source `{shorten(target, 80)}` only works on one computer."
                " Save its text in the workspace and cite that."
            )
        if WEB.match(target):
            return (
                f"the source `{shorten(target, 80)}` is a web page,"
                " and the tools never use the network."
                " Save its text in the workspace and cite that."
            )
        line_range = read_line_range(fragment) if has_lines else None
        if isinstance(line_range, str):
            return line_range
        found, problem = self._find_source(page, address)
        if problem:
            return problem

        source = self._load_source(found)
        if source.is_binary:
            return (
                f"the source {found} can't be read as text. Save its text beside it and cite that."
            )
        if source.error:
            return f"the source {found} can't be read: {source.error}"
        if line_range and line_range[1] > source.line_count:
            size = count(source.line_count, "line")
            return f"`#{fragment}` goes past the end: {found} has {size}."
        return compare_words(words, found, source, line_range)

    def _find_source(self, page: str, address: str) -> tuple[str, str]:
        """Return the path of a source, and what's wrong with it."""
        itself = "this quote names its own file as its source. Name the text that it comes from."
        shown = shorten(address, 80)
        outside = f"the source `{shown}` is outside the workspace. Copy it in and cite the copy."
        decoded = unquote(address.partition("?")[0])
        if not decoded:
            return "", itself
        start = "" if decoded.startswith("/") else posixpath.dirname(page)
        path = posixpath.normpath(posixpath.join(start, decoded.lstrip("/")))
        if path == ".." or path.startswith("../"):
            return "", outside
        state, found = self._workspace.locate(path) if path != "." else ("ok", ".")
        problem = {
            "shortcut": outside,
            "missing": f"the source `{shown}` isn't there: there is no {path}.",
            "spelling": f"the source `{shown}` is spelled differently from {found}."
            " Capitals count on some computers.",
            "ignored": f"the source {found} is a file that git ignores, so it wasn't read."
            " Add --include-ignored to check it.",
        }.get(state, "")
        return found, problem or (itself if found == page else "")

    def _load_source(self, path: str) -> LoadedSource:
        if self._last_source is not None and self._last_source[0] == path:
            return self._last_source[1]
        try:
            raw = self._workspace.read(path)
        except UnreadableError as error:
            if isinstance(error.__cause__, UnicodeDecodeError):
                loaded = LoadedSource(is_binary=True)
            else:
                loaded = LoadedSource(error=str(error))
        else:
            if "\0" in raw:
                loaded = LoadedSource(is_binary=True)
            else:
                line_count = raw.count("\n") + (not raw.endswith("\n") and raw != "")
                raw_lines = raw.split("\n")
                if path.lower().endswith((".vtt", ".srt")):
                    raw_lines = strip_captions(raw_lines)
                loaded = LoadedSource(raw_lines=raw_lines, line_count=line_count)
        self._last_source = (path, loaded)
        return loaded


def read_line_range(fragment: str) -> tuple[int, int] | str:
    """Return the lines that a link names, or what's wrong with them."""
    match = LINES.fullmatch(fragment)
    if not match:
        return (
            f"`#{fragment}` doesn't name lines. Write `#L3` or `#L12-L14`,"
            " or leave out the part that starts with `#`."
        )
    first = int(match[1])
    last = int(match[2] or first)
    if first == 0 or last == 0:
        return f"`#{fragment}` isn't a line: the first line of a file is `#L1`."
    if last < first:
        return (
            f"`#{fragment}` isn't a range of lines: the first line comes first, as in `#L12-L14`."
        )
    return first, last


def compare_words(
    words: str, path: str, source: LoadedSource, line_range: tuple[int, int] | None
) -> str:
    """Return how a quote differs from its source, or an empty text."""
    parts, has_gap = split_quote_parts(words)
    if not parts or not all(has_letter_or_digit(part) for part in parts):
        return "there are no words to look for in this quote."
    if has_gap and line_range is None:
        return "a quote with a gap needs the lines it comes from, as in `#L12-L14`."

    prepared = [prepare_text(part, keep_hyphens=None) for part in parts]
    hyphen_pairs = extract_hyphen_pairs([part.display for part in prepared])
    lines = source.raw_lines or []
    first, last = line_range or (1, source.line_count)
    cut_start = cut_end = False
    if line_range:
        cut_start, cut_end = find_line_cuts(lines, source.line_count, first, last)
    text = prepare_text("\n".join(lines[first - 1 : last]), keep_hyphens=hyphen_pairs)
    start_at = 0
    for part in prepared:
        end = find_whole_match(text, part, start_at, cut_start=cut_start, cut_end=cut_end)
        if end < 0:
            return describe_missing(
                path,
                part,
                start_at,
                text,
                source,
                line_range,
                hyphen_pairs,
                cut_start=cut_start,
                cut_end=cut_end,
            )
        start_at = end
    return ""


def shorten(text: str, limit: int) -> str:
    """Cut text longer than limit to limit - 3 characters plus '...'."""
    return text if len(text) <= limit else f"{text[: limit - 3]}..."


def strip_list_marks(line: str, in_list: bool) -> tuple[bool, bool, str]:
    """Return if a list stays open, if an item starts, and the rest."""
    if not line.strip():
        return in_list, False, line
    pattern = ANY_LIST_MARK if in_list else OPEN_LIST_MARK
    mark = pattern.match(line)
    if mark:
        place = mark.end()
        while place < len(line) and (more := ANY_LIST_MARK.match(line, place)):
            place = more.end()
        return True, True, line[place:]
    if in_list and line[0] in " \t":
        return True, False, line.lstrip(" \t")
    return False, False, line


def find_quote_blocks(lines: list[str]) -> list[QuoteBlock]:
    """Collect consecutive block quote lines, including inside lists."""
    blocks: list[QuoteBlock] = []
    block_start = 0
    block_lines: list[str] = []
    in_list = False
    for number, line in enumerate(lines, start=1):
        was_in_list = in_list
        in_list, starts_item, remainder = strip_list_marks(line, in_list)
        depth, body = split_quote(remainder)
        if depth == 0:
            if block_lines:
                blocks.append(QuoteBlock(block_start, block_lines))
                block_lines = []
            continue
        if block_lines and (starts_item or (was_in_list and not in_list)):
            blocks.append(QuoteBlock(block_start, block_lines))
            block_lines = []
        if not block_lines:
            block_start = number
        block_lines.append(body)
    if block_lines:
        blocks.append(QuoteBlock(block_start, block_lines))
    return blocks


def parse_quote_block(block: QuoteBlock, definitions: dict[str, str]) -> ParsedQuote | None:
    """Return a quote and its source link, or None for a callout."""
    paragraphs: list[list[str]] = []
    current: list[str] = []
    for line in block.lines:
        if line.strip():
            current.append(line)
        elif current:
            paragraphs.append(current)
            current = []
    if current:
        paragraphs.append(current)
    if not paragraphs:
        return ParsedQuote(block.line, "", None)
    if CALLOUT.match(paragraphs[0][0].lstrip()):
        return None
    last = "\n".join(paragraphs[-1]).strip()
    source = parse_source_link(last, definitions)
    if source is None:
        return ParsedQuote(block.line, "", None)
    words = "\n\n".join("\n".join(paragraph) for paragraph in paragraphs[:-1])
    return ParsedQuote(block.line, words, source)


def find_closing_bracket(text: str) -> int:
    """Return the index of the bracket matching text[0], or -1."""
    depth = 1
    place = 1
    length = len(text)
    while place < length:
        char = text[place]
        if char == "\\":
            place += 2
            continue
        if char == "[":
            depth += 1
        elif char == "]":
            depth -= 1
            if depth == 0:
                return place
        place += 1
    return -1


def parse_source_link(text: str, definitions: dict[str, str]) -> str | None:
    """Return the address if text is a single link, otherwise None."""
    if not text or text[0] not in "[<":
        return None
    if text[0] == "<":
        match = AUTOLINK.fullmatch(text)
        return match[1] if match else None
    close = find_closing_bracket(text)
    if close < 0:
        return None
    after = close + 1
    if after < len(text) and text[after] == "(":
        start = GAP.match(text, after + 1).end()
        found = read_target(text, start)
        if not found:
            return None
        target, end = found
        gap = GAP.match(text, end).end()
        if gap > end and not text.startswith(")", gap):
            title_end = skip_title(text, gap)
            if not title_end:
                return None
            gap = GAP.match(text, title_end).end()
        if gap == len(text) - 1 and text.endswith(")"):
            return unescape(target) or None
        return None
    if after < len(text) and text[after] == "[":
        label = LABEL.fullmatch(text, after)
        if not label:
            return None
        named = label[1] if label[1].strip() else text[1:close]
        key = read_label(named)
        target = definitions.get(key)
        return (unescape(target) or None) if target is not None else None
    if after == len(text):
        inner = text[1:close]
        if not SHORTCUT_LABEL.fullmatch(inner):
            return None
        key = read_label(inner)
        target = definitions.get(key)
        return (unescape(target) or None) if target is not None else None
    return None


def strip_captions(lines: list[str]) -> list[str]:
    """Blank the times, names and tags of captions."""
    cleaned = list(lines)
    for index, line in enumerate(lines):
        if not CAPTION_TIME.fullmatch(line):
            continue
        cleaned[index] = ""
        if index > 0:
            above = lines[index - 1].strip()
            is_cue_number = bool(DIGITS_ONLY.fullmatch(above))
            is_cue_name = index == 1 or not lines[index - 2].strip()
            if above and (is_cue_number or is_cue_name):
                cleaned[index - 1] = ""
    return [
        CAPTION_TAG.sub("", line) if "<" in line or "{\\" in line else line for line in cleaned
    ]


def split_quote_parts(words: str) -> tuple[list[str], bool]:
    """Split a quote at bracketed gaps and drop empty parts."""
    has_gap = GAP_MARKER.search(words) is not None
    parts = [part for part in GAP_MARKER.split(words) if part.strip()]
    return parts, has_gap


def has_letter_or_digit(text: str) -> bool:
    """Return whether text holds at least one letter or digit."""
    return any(unicodedata.category(char)[0] in "LN" for char in text)


def is_letter(char: str) -> bool:
    """Return whether a character is a letter in any script."""
    return unicodedata.category(char)[0] == "L"


def is_ln(char: str) -> bool:
    """Return whether a character is a letter or digit."""
    return unicodedata.category(char)[0] in "LN"


def is_num(char: str) -> bool:
    """Return whether a character is a digit or number."""
    return unicodedata.category(char)[0] == "N"


def is_spaceless(char: str) -> bool:
    """Return whether a character's script has no spaces."""
    return SPACELESS.match(char) is not None


def join_line_hyphens(text: str, keep_hyphens: frozenset[str] | None) -> str:
    """Join or keep words split by a hyphen at the end of a line."""
    if "\n" not in text or not any(mark in text for mark in LINE_HYPHENS):
        return text
    pieces: list[str] = []
    copied = 0
    length = len(text)
    newline = text.find("\n")
    while newline >= 0:
        hyphen = newline - 1
        while hyphen >= 0 and text[hyphen] in " \t":
            hyphen -= 1
        right = newline + 1
        while right < length and text[right] in " \t":
            right += 1
        if (
            hyphen >= 1
            and text[hyphen] in LINE_HYPHENS
            and is_letter(text[hyphen - 1])
            and right < length
            and is_letter(text[right])
        ):
            if keep_hyphens is None:
                replacement = "-"
            elif not keep_hyphens:
                replacement = ""
            else:
                left_start = hyphen
                while left_start > 0 and is_letter(text[left_start - 1]):
                    left_start -= 1
                right_end = right
                while right_end < length and is_letter(text[right_end]):
                    right_end += 1
                pair = f"{text[left_start:hyphen]}-{text[right:right_end]}"
                replacement = "-" if pair in keep_hyphens else ""
            pieces.append(text[copied:hyphen])
            pieces.append(replacement)
            copied = right
        newline = text.find("\n", right)
    if not pieces:
        return text
    pieces.append(text[copied:])
    return "".join(pieces)


@functools.lru_cache(maxsize=2)  # many quotes in a row share one source
def prepare_text(text: str, keep_hyphens: frozenset[str] | None) -> PreparedText:
    """Normalize text for comparison while keeping original dashes."""
    is_ascii = text.isascii()
    if not is_ascii:
        text = unicodedata.normalize("NFC", text)
        text = text.translate(QUOTE_MARKS_TABLE)
        if "\u2026" in text:
            text = text.replace("\u2026", "...")
    text = join_line_hyphens(text, keep_hyphens)
    text = WHITESPACE.sub(" ", text).strip()
    if not is_ascii:
        text = SPACE_AROUND_SPACELESS.sub("", text)
    search = text if is_ascii else text.translate(DASH_TABLE)
    return PreparedText(text, search)


def extract_hyphen_pairs(parts: list[str]) -> frozenset[str]:
    """Collect adjacent hyphenated letter pairs from quote parts."""
    pairs: set[str] = set()
    for text in parts:
        if not any(mark in text for mark in SPLIT_HYPHENS):
            continue
        length = len(text)
        for index, char in enumerate(text):
            if char not in SPLIT_HYPHENS:
                continue
            if index == 0 or index + 1 >= length:
                continue
            if not is_letter(text[index - 1]) or not is_letter(text[index + 1]):
                continue
            left_start = index
            while left_start > 0 and is_letter(text[left_start - 1]):
                left_start -= 1
            right_end = index + 1
            while right_end < length and is_letter(text[right_end]):
                right_end += 1
            pairs.add(f"{text[left_start:index]}-{text[index + 1 : right_end]}")
    return frozenset(pairs)


def find_line_cuts(
    raw_lines: list[str], line_count: int, first: int, last: int
) -> tuple[bool, bool]:
    """Return whether lines start or end inside a split word."""
    cut_start = False
    if first > 1:
        before = raw_lines[first - 2].rstrip(" \t")
        current = raw_lines[first - 1].lstrip(" \t")
        if (
            len(before) >= 2
            and before[-1] in LINE_HYPHENS
            and is_letter(before[-2])
            and current
            and is_letter(current[0])
        ):
            cut_start = True
    cut_end = False
    if last < line_count:
        current = raw_lines[last - 1].rstrip(" \t")
        after = raw_lines[last].lstrip(" \t")
        if (
            len(current) >= 2
            and current[-1] in LINE_HYPHENS
            and is_letter(current[-2])
            and after
            and is_letter(after[0])
        ):
            cut_end = True
    return cut_start, cut_end


def is_inside_word(text: str, pos: int, *, cut_start: bool, cut_end: bool) -> bool:
    """Return whether position pos falls inside a word or number."""
    length = len(text)
    if pos <= 0:
        return cut_start
    if pos >= length:
        return cut_end
    if cut_end and pos == length - 1 and text[pos] in LINE_HYPHENS:
        return True
    left = text[pos - 1]
    right = text[pos]
    cat_l = unicodedata.category(left)[0]
    cat_r = unicodedata.category(right)[0]
    if cat_r == "M":
        return True
    left_word = cat_l in "LMN" or left in JOIN_WORD_CHARS
    right_word = cat_r in "LMN" or right in JOIN_WORD_CHARS
    if left_word and right_word and not is_spaceless(left) and not is_spaceless(right):
        return True
    if left in WORD_JOINERS and pos >= 2 and is_ln(text[pos - 2]) and cat_r in "LN":
        return True
    if right in WORD_JOINERS and pos + 1 < length and cat_l in "LN" and is_ln(text[pos + 1]):
        return True
    if left in WORD_HYPHENS and cat_r == "N" and not (pos >= 2 and is_ln(text[pos - 2])):
        return True
    if left in NUM_SEPARATORS and pos >= 2 and is_num(text[pos - 2]) and cat_r == "N":
        return True
    if right in NUM_SEPARATORS and pos + 1 < length and cat_l == "N" and is_num(text[pos + 1]):
        return True
    return False


def advance_past_word(text: str, pos: int, *, cut_start: bool, cut_end: bool) -> int:
    """Jump forward past the word containing pos."""
    length = len(text)
    place = pos + 1
    while place < length and is_inside_word(text, place, cut_start=cut_start, cut_end=cut_end):
        place += 1
    return place


def find_whole_match(
    source: PreparedText,
    part: PreparedText,
    start_at: int,
    *,
    cut_start: bool,
    cut_end: bool,
) -> int:
    """Return the end index of part as whole words, or -1."""
    haystack = source.search
    display = source.display
    needle = part.search
    length = len(needle)
    limit = len(haystack)
    pos = start_at
    while pos < limit:
        found = haystack.find(needle, pos)
        if found < 0:
            return -1
        end = found + length
        if is_inside_word(display, found, cut_start=cut_start, cut_end=cut_end):
            pos = advance_past_word(display, found, cut_start=cut_start, cut_end=cut_end)
            continue
        if is_inside_word(display, end, cut_start=cut_start, cut_end=cut_end):
            # Only one word on: "into into in" holds "into in" too.
            pos = advance_past_word(display, found, cut_start=cut_start, cut_end=cut_end)
            continue
        return end
    return -1


def find_start_whole(
    source: PreparedText, needle: str, start_at: int, *, cut_start: bool, cut_end: bool
) -> int:
    """Return the start index of needle at a word start, or -1."""
    haystack = source.search
    display = source.display
    limit = len(haystack)
    pos = start_at
    while pos < limit:
        found = haystack.find(needle, pos)
        if found < 0:
            return -1
        if not is_inside_word(display, found, cut_start=cut_start, cut_end=cut_end):
            return found
        pos = advance_past_word(display, found, cut_start=cut_start, cut_end=cut_end)
    return -1


def find_longest_prefix(
    source: PreparedText,
    part: PreparedText,
    start_at: int,
    *,
    cut_start: bool,
    cut_end: bool,
) -> tuple[int, int]:
    """Return (length, source_start) of the longest prefix found."""
    low, high = 0, len(part.search)
    best_pos = -1
    while low < high:
        mid = (low + high + 1) // 2
        pos = find_start_whole(
            source, part.search[:mid], start_at, cut_start=cut_start, cut_end=cut_end
        )
        if pos >= 0:
            low = mid
            best_pos = pos
        else:
            high = mid - 1
    return low, best_pos


def describe_missing(
    path: str,
    part: PreparedText,
    start_at: int,
    target_text: PreparedText,
    loaded: LoadedSource,
    line_range: tuple[int, int] | None,
    hyphen_pairs: frozenset[str],
    *,
    cut_start: bool,
    cut_end: bool,
) -> str:
    """Explain why a quote part was not found in the source."""
    shown = shorten(part.display, 60)
    if line_range is None:
        where = ""
    elif line_range[0] == line_range[1]:
        where = f" on line {line_range[0]}"
    else:
        where = f" on lines {line_range[0]}-{line_range[1]}"

    if (
        start_at > 0
        and find_whole_match(target_text, part, 0, cut_start=cut_start, cut_end=cut_end) >= 0
    ):
        return (
            f"`{shown}` isn't in {path}{where} after the words before the gap."
            " The parts have to be in the same order as in the source."
        )

    if line_range is not None:
        raw_lines = loaded.raw_lines or []
        whole_text = prepare_text(
            "\n".join(raw_lines[: loaded.line_count]), keep_hyphens=hyphen_pairs
        )
        if find_whole_match(whole_text, part, 0, cut_start=False, cut_end=False) >= 0:
            return (
                f"`{shown}` isn't in {path}{where}."
                " It's elsewhere in that file, so the line numbers are wrong."
            )

    if target_text.search.find(part.search) >= 0:
        return (
            f"`{shown}` isn't in {path}{where} as whole words."
            " It starts or ends inside a longer word or number there."
        )

    offset, source_pos = find_longest_prefix(
        target_text, part, start_at, cut_start=cut_start, cut_end=cut_end
    )
    if (
        offset > 0
        and offset < len(part.display)
        and part.display[offset] == " "
        and source_pos + offset == len(target_text.display)
    ):
        back = offset + 1
    else:
        back = offset
        while back > 0:
            prev_char = part.display[back - 1]
            cur_char = part.display[back] if back < len(part.display) else ""
            if (
                prev_char == " "
                or is_spaceless(prev_char)
                or (cur_char and is_spaceless(cur_char))
            ):
                break
            back -= 1
    if back > 0:
        quote_tail = part.display[back : back + 30].rstrip(" ")
        source_at = source_pos + back
        source_tail = target_text.display[source_at : source_at + 30].rstrip(" ")
        if not source_tail:
            return (
                f"`{shown}` isn't in {path}{where}."
                f" The quote says `{quote_tail}`, and the source ends there."
            )
        return (
            f"`{shown}` isn't in {path}{where}."
            f" The quote says `{quote_tail}`, the source says `{source_tail}`."
        )

    return f"`{shown}` isn't in {path}{where}."


def resolve_files(
    parser: argparse.ArgumentParser, workspace: Workspace, requested: list[str]
) -> list[str]:
    """Return the files named with --file, or stop."""
    seen: set[str] = set()
    files: list[str] = []
    for raw in requested:
        path = raw.replace(os.sep, "/")
        if not path or path.startswith("/") or path.endswith("/"):
            parser.error(f"--file {raw}: there is no such file in the workspace")
        normalized = posixpath.normpath(path)
        if normalized in (".", "..") or normalized.startswith("../"):
            parser.error(f"--file {raw}: there is no such file in the workspace")
        state, found = workspace.locate(normalized)
        if state in ("missing", "spelling", "shortcut"):
            parser.error(f"--file {raw}: there is no such file in the workspace")
        if not (workspace.root / found).is_file():
            parser.error(f"--file {raw}: there is no such file in the workspace")
        if not is_markdown(found):
            parser.error(f"--file {raw}: this isn't a Markdown file")
        if state == "ignored":
            parser.error(f"--file {raw}: git ignores this file. Add --include-ignored to check it")
        if found not in seen:
            seen.add(found)
            files.append(found)
    files.sort()
    return files


def main(argv: list[str] | None = None) -> int:
    """Check the quotes, and print what's wrong with them."""
    parser = build_parser(
        "verify_quotes",
        "Check that every quote in a workspace's Markdown files stands in its source.",
    )
    parser.add_argument(
        "--file",
        action="append",
        default=[],
        metavar="PATH",
        help="check only this Markdown file, requiring a source for every quote",
    )
    arguments = parser.parse_args(argv)
    workspace = open_workspace(parser, arguments)
    if arguments.file:
        files = resolve_files(parser, workspace, arguments.file)
        require_all = True
    else:
        files = workspace.markdown
        require_all = False

    verifier = QuoteVerifier(workspace, files, require_all=require_all)
    verifier.run()

    if not files:
        empty = "no Markdown files"
    elif verifier.quotes_checked == 0:
        empty = "no quotes with a source"
    else:
        empty = ""

    notes = (
        [f"Not checked: {count(verifier.no_source, 'quote')} without a source."]
        if verifier.no_source
        else []
    )
    report = Report(
        tool="verify_quotes",
        checked={"quote": verifier.quotes_checked, "file": verifier.files_read},
        findings=verifier.findings,
        empty=empty,
        notes=notes,
        more={"not_checked": {"no_source": verifier.no_source}},
    )
    return print_report(report, workspace, arguments)


if __name__ == "__main__":
    run(main)
