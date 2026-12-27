"""Make and refresh the listings of a workspace's collections (FSD-004).

A listing is a table with a line for each note in a folder. This tool
writes and deletes only the listings that it made itself, and it never
changes a note.
"""

import argparse
import hashlib
import os
import posixpath
import re
import unicodedata
from datetime import date
from typing import NamedTuple

from _common import (
    Finding,
    Header,
    Report,
    UnreadableError,
    Workspace,
    build_parser,
    count,
    find_headings,
    hide_code_and_comments,
    is_markdown,
    open_workspace,
    print_report,
    read_header,
    read_words,
    run,
    show,
    split_quote,
    write_text,
)

LISTING = "_listing.md"
WARNING = (
    "<!-- Made by build_listing.py. Don't edit it: change the note, then run the tool again. -->"
)
FIELD_NAME = re.compile(r"[^\W\d_][\w-]*")
FIRST_LINE = re.compile(
    r"<!-- folderflow listing 1 \| fields: (.+) \| sort: (.+) \| check: ([0-9a-f]{12}) -->"
)
# Stands for "no field". No field can have this name.
NONE = "-"
DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
# Python refuses to read a number with thousands of digits.
WHOLE_NUMBER = re.compile(r"[+-]?[0-9]{1,30}")
# What Markdown would read as something else inside a table cell.
SPECIAL = re.compile(r"[\\`*\[\]<|]|(?<!\w)_|_(?!\w)|~(?=~)|(?<=~)~|&(?=#?\w+;)")
NOT_IN_A_LINK = re.compile(r"[\0-,/:-@\[-^`{-\x7f\s]")


class Settings(NamedTuple):
    """Which fields a listing shows, and which one it's sorted by."""

    fields: tuple[str, ...] = ()
    sort: str = ""

    def describe(self) -> str:
        """Return the flags that ask for these settings."""
        fields = f" --fields {','.join(self.fields)}" if self.fields else ""
        return fields + (f" --sort {self.sort}" if self.sort else "")


class Note(NamedTuple):
    """What a listing needs to know about a note."""

    path: str
    title: str
    fields: dict[str, str | None]


class ListingBuilder:
    """Makes listings, and remembers what it did and what's wrong."""

    def __init__(self, workspace: Workspace, *, only_check: bool, allow_empty: bool) -> None:
        """Get ready. Nothing is read yet."""
        self.findings: list[Finding] = []
        self.listings = 0
        self.notes = 0
        self.written: list[tuple[str, int]] = []
        self.deleted: list[str] = []
        self.further_down: dict[str, int] = {}
        self._workspace = workspace
        self._only_check = only_check
        self._allow_empty = allow_empty
        self._notes: dict[str, list[str]] = {}
        for path in workspace.markdown:
            folder, name = posixpath.split(path)
            if name.lower() != "readme.md" and not name.startswith("_"):
                self._notes.setdefault(folder, []).append(path)

    def build(self, folder: str, wanted: Settings | None = None) -> None:
        """Make or refresh the listing of one folder.

        Without settings, those in the listing that's there count.
        """
        place = posixpath.join(folder, LISTING)
        old = None
        if place in self._workspace.files:
            self.listings += 1
            try:
                old = self._workspace.read(place)
            except UnreadableError as error:
                self.findings.append(Finding("read", place, None, str(error)))
                return
            stored = read_settings(old)
            if stored is None:
                message = "this listing wasn't made by the tool, so it's left alone."
                self._complain(place, f"{message} Rename it, then run the tool again.", 1)
                return
            wanted = wanted or stored
            if not is_untouched(old):
                message = "somebody edited this listing by hand, so it's left alone."
                message += " Put the change in the note it belongs to, delete this file,"
                self._complain(place, f"{message} then run the tool with {ask(folder, wanted)}.")
                return
        elif os.path.lexists(self._workspace.root / place):
            self._complain(place, self._explain_what_is_there(place))
            return
        wanted = wanted or Settings()

        self._count_further_down(folder)
        paths = self._notes.get(folder, [])
        if not paths:
            self._handle_empty(folder, place, is_there=old is not None)
            return
        self.listings += old is None
        notes = self._read_notes(paths)
        if notes is None or not self._check_fields(folder, notes, wanted):
            return
        name = posixpath.basename(folder) or self._workspace.root.name
        text = write_listing(name, notes, wanted)
        if text == old:
            return
        if not self._only_check:
            self._write(place, text, len(notes))
        elif old is None:
            message = (
                f"there is no listing here yet. Run build_listing.py with {ask(folder, wanted)}."
            )
            self._complain(place, message)
        else:
            self._complain(place, "this listing is out of date. Run build_listing.py.")

    def _complain(self, path: str, message: str, line: int | None = None) -> None:
        self.findings.append(Finding("listing", path, line, message))

    def _explain_what_is_there(self, place: str) -> str:
        reasons = {skipped.path: skipped.reason for skipped in self._workspace.skipped}
        if place not in reasons:
            message = "something else has this name, so it's left alone."
            return f"{message} Rename it, then run the tool again."
        message = f"this was skipped ({reasons[place]}), so it's left alone."
        if reasons[place] == "git ignores it":
            return f"{message} Add --include-ignored to refresh it."
        return f"{message} Rename it, then run the tool again."

    def _count_further_down(self, folder: str) -> None:
        start = f"{folder}/" if folder else ""
        number = sum(
            len(paths)
            for other, paths in self._notes.items()
            if other != folder and other.startswith(start)
        )
        if number:
            self.further_down[folder or "the workspace"] = number

    def _handle_empty(self, folder: str, place: str, *, is_there: bool) -> None:
        if not is_there:
            if not self._allow_empty:
                message = "there are no notes here, so there's nothing to list."
                self._complain(folder or ".", message)
        elif any(
            posixpath.dirname(skipped.path) == folder and is_markdown(skipped.path)
            for skipped in self._workspace.skipped
        ):
            # The notes aren't gone. We only didn't look at them.
            self._complain(place, "every note here was skipped, so this listing is left alone.")
        elif self._only_check:
            self._complain(place, "this listing is out of date. Run build_listing.py.")
        else:
            try:
                (self._workspace.root / place).unlink()
            except OSError as error:
                self._complain(place, f"this file can't be deleted: {error.strerror}.")
            else:
                self.deleted.append(place)

    def _read_notes(self, paths: list[str]) -> list[Note] | None:
        notes = []
        self.notes += len(paths)
        before = len(self.findings)
        for path in paths:
            try:
                path.encode()
            except UnicodeEncodeError:
                self._complain(path, "this file's name isn't valid text. Rename it.")
                continue
            try:
                text = self._workspace.read(path)
            except UnreadableError as error:
                self.findings.append(Finding("read", path, None, str(error)))
                continue
            header = read_header(text)
            for line, problem in header.problems:
                self.findings.append(Finding("header", path, line, problem))
            notes.append(Note(path, find_title(path, text, header), header.fields))
        return notes if len(self.findings) == before else None

    def _check_fields(self, folder: str, notes: list[Note], wanted: Settings) -> bool:
        before = len(self.findings)
        for field in wanted.fields:
            if not any(field in note.fields for note in notes):
                message = f"no note here has a `{field}`."
                message += " Check the spelling, or leave it out of the listing."
                self._complain(folder or ".", message)
            for note in notes:
                if note.fields.get(field, "") is None:
                    message = f"`{field}` isn't a single line of text, so a listing can't show it."
                    message += " Put quotes around it, or leave it out of the listing."
                    self._complain(note.path, message)
        values = [(note, note.fields.get(wanted.sort)) for note in notes]
        if any(is_date(value) for _, value in values if value):
            for note, value in values:
                if value and not is_date(value):
                    message = f"`{wanted.sort}` is a date in other notes, and `{value}` here."
                    self._complain(note.path, f"{message} Write it like 2027-01-31.")
        return len(self.findings) == before

    def _write(self, place: str, text: str, number: int) -> None:
        try:
            write_text(self._workspace.root / place, text)
        except OSError as error:
            self._complain(place, f"this file can't be written: {error.strerror}.")
        else:
            self.written.append((place, number))


def ask(folder: str, settings: Settings) -> str:
    """Return the flags that make a folder's listing, to be copied."""
    name = folder or "."
    name = f'"{name}"' if re.search(r"[^\w./-]", name) else name
    return f"`--collection {name}{settings.describe()}`"


def read_settings(text: str) -> Settings | None:
    """Return a listing's settings, or None if it isn't one of ours."""
    first = FIRST_LINE.fullmatch(text.partition("\n")[0])
    if not first:
        return None
    fields = () if first[1] == NONE else tuple(first[1].split(", "))
    sort = "" if first[2] == NONE else first[2]
    if not all(FIELD_NAME.fullmatch(name) for name in (*fields, *filter(None, [sort]))):
        return None
    return Settings(fields, sort)


def is_untouched(text: str) -> bool:
    """Return whether a listing is still as the tool wrote it."""
    first = FIRST_LINE.match(text)
    return take_fingerprint(text[: first.start(3)] + text[first.end(3) :]) == first[3]


def take_fingerprint(text: str) -> str:
    """Return the fingerprint of a listing that has none in it."""
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def find_title(path: str, text: str, header: Header) -> str:
    """Return the title of a note: a heading, a field or its name."""
    lines = text.split("\n")
    lines, _ = hide_code_and_comments([""] * header.length + lines[header.length :])
    for heading in find_headings(lines):
        is_quoted = split_quote(lines[heading.line - 1])[0] > 0
        if heading.level == 1 and not is_quoted and (words := read_words(heading.text).split()):
            return " ".join(words)
    return header.fields.get("title") or posixpath.splitext(posixpath.basename(path))[0]


def is_date(value: str) -> bool:
    """Return whether a value is a day that exists, as in 2027-01-31."""
    if not DATE.fullmatch(value):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def find_place(note: Note, sort: str) -> tuple:
    """Return what decides where a note comes in the listing."""
    value = note.fields.get(sort) or ""
    if not value:
        kind, number = 2, 0
    elif WHOLE_NUMBER.fullmatch(value):
        kind, number, value = 0, int(value), ""
    else:
        kind, number = 1, 0
    name = unicodedata.normalize("NFC", note.path)
    return kind, number, fold_letters(value), fold_letters(note.title), note.title, name


def fold_letters(text: str) -> str:
    """Return a text in the form in which two are put in order."""
    return unicodedata.normalize("NFC", text).casefold()


def write_cell(text: str) -> str:
    """Return a text that Markdown shows as it is, in a table."""
    return SPECIAL.sub(lambda match: f"\\{match[0]}", text)


def write_target(name: str) -> str:
    """Return a file's name in a form that works in every link."""
    return NOT_IN_A_LINK.sub(
        lambda match: "".join(f"%{byte:02X}" for byte in match[0].encode()), name
    )


def write_listing(name: str, notes: list[Note], settings: Settings) -> str:
    """Return the whole text of a listing."""
    fields, sort = settings
    start = f"<!-- folderflow listing 1 | fields: {', '.join(fields) or NONE}"
    start += f" | sort: {sort or NONE} | check: "
    lines = [
        " -->",
        WARNING,
        "",
        f"# {write_cell(name)}",
        "",
        f"{count(len(notes), 'note')}, sorted by {write_cell(sort or 'title')}.",
        "",
        f"| {' | '.join(['Note', *map(write_cell, fields)])} |",
        "|" + "---|" * (len(fields) + 1),
    ]
    for note in sorted(notes, key=lambda note: find_place(note, sort)):
        target = write_target(posixpath.basename(note.path))
        cells = [f"[{write_cell(note.title)}]({target})"]
        cells += [write_cell(note.fields.get(field) or "") for field in fields]
        lines.append(f"| {' | '.join(cells)} |")
    rest = "\n".join(lines) + "\n"
    return start + take_fingerprint(start + rest) + rest


def read_wanted(parser: argparse.ArgumentParser, arguments: argparse.Namespace) -> Settings | None:
    """Return the settings that the flags ask for, or stop."""
    if arguments.fields is None and arguments.sort is None:
        return None
    if arguments.collection is None:
        parser.error("--fields and --sort need --collection")
    fields = [name.strip() for name in (arguments.fields or "").split(",")]
    fields = [] if arguments.fields is None else fields
    sort = (arguments.sort or "").strip()
    asked = [("--fields", name) for name in fields]
    asked += [("--sort", sort)] if arguments.sort is not None else []
    for flag, name in asked:
        if not FIELD_NAME.fullmatch(name):
            parser.error(f"{flag}: `{name}` can't be the name of a field")
    return Settings(tuple(dict.fromkeys([*fields, *filter(None, [sort])])), sort)


def find_collection(parser: argparse.ArgumentParser, workspace: Workspace, name: str) -> str:
    """Return the path of a collection's folder, or stop."""
    path = posixpath.normpath(name.replace(os.sep, "/")) if name else ""
    missing = f"--collection {name}: there is no such folder in the workspace"
    if not path or path.startswith(("/", "../")) or path == "..":
        parser.error(missing)
    if path == ".":
        return ""
    for skipped in workspace.skipped:
        if path == skipped.path or path.startswith(f"{skipped.path}/"):
            parser.error(f"--collection {name}: this folder was skipped ({skipped.reason})")
    state, found = workspace.locate(path)
    if state != "ok" or not (workspace.root / found).is_dir():
        parser.error(missing)
    return found


def describe_changes(builder: ListingBuilder) -> list[str]:
    """Return a line for each file that was written or deleted."""
    lines = [f"Wrote {place}: {count(number, 'note')}." for place, number in builder.written]
    return lines + [f"Deleted {place}: its notes are gone." for place in builder.deleted]


def main(argv: list[str] | None = None) -> int:
    """Make, refresh or check the listings, and print what happened."""
    parser = build_parser(
        "build_listing", "Make and refresh the listings of a workspace's collections."
    )
    parser.add_argument("--collection", metavar="FOLDER", help="make the listing of this folder")
    parser.add_argument("--fields", metavar="A,B", help="the fields to show")
    parser.add_argument("--sort", metavar="FIELD", help="the field to sort by")
    parser.add_argument(
        "--check", action="store_true", help="only say what's out of date, and write nothing"
    )
    arguments = parser.parse_args(argv)
    wanted = read_wanted(parser, arguments)
    workspace = open_workspace(parser, arguments)
    if arguments.collection is None:
        names = [path for path in workspace.files if posixpath.basename(path) == LISTING]
        folders = [posixpath.dirname(path) for path in names]
    else:
        folders = [find_collection(parser, workspace, arguments.collection)]

    builder = ListingBuilder(
        workspace, only_check=arguments.check, allow_empty=arguments.allow_empty
    )
    for folder in folders:
        builder.build(folder, wanted)
    changes = describe_changes(builder)
    if changes and not arguments.json:
        print(*map(show, changes), sep="\n", end="\n\n")
    report = Report(
        tool="build_listing",
        checked={"listing": builder.listings, "note": builder.notes},
        findings=builder.findings,
        empty="" if folders else "no listings",
        notes=[
            f"Not listed: {count(number, 'note')} in folders inside {folder}."
            for folder, number in builder.further_down.items()
        ],
        more={
            "written": [place for place, _ in builder.written],
            "deleted": builder.deleted,
            "not_listed": sum(builder.further_down.values()),
        },
    )
    return print_report(report, workspace, arguments)


if __name__ == "__main__":
    run(main)
