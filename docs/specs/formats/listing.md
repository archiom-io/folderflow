---
status: approved
approved-by: "@raju-h"
approved-on: 2026-12-23
owner: "@raju-h"
last-reviewed: 2026-12-23
---

# Notes, headers and listings: `_listing.md`

A collection is a folder of notes. Its listing is one table with a line per note, made by a tool, so that an agent finds the right note without opening them all.

## A note

```markdown
---
stage: draft sent
next: 2027-01-12
---

# Lakeside Bakery

Wants a new website before Easter. Prefers email.
```

A note is a Markdown file about one thing: a header, a title, then text. Notes sit directly in the collection's folder. The template for a new one lives in the kit.

## The header

Every folderflow format that has a header uses this one. It's a small part of YAML, the language other apps use for the same thing. What we accept is also valid YAML and reads the same there.

1. **It starts on the first line** with `---`, and ends with the next `---`.
2. **One field per line:** a name, a colon, a space and the value. A name starts with a letter and has letters, digits, `-` and `_`.
3. **Values are text**, taken as written. Write dates as `2027-01-12`, so that they sort.
4. **Put quotes around a value** that has a colon and a space in it, a space and a `#`, or that ends in a colon. Do the same when it starts with one of these: ``[ ] { } , & * ! | > % @ ` ' " #``, or with a `-` or `?` and a space. Close the quotes on the same line.
5. **No tabs, and no field twice.**

Empty lines, and lines that start with `#`, are skipped. So are lists and longer values that other apps put there: a tool complains about them only if it needs that field.

## A listing

```markdown
<!-- folderflow listing 1 | fields: stage, next | sort: next | check: 5e1486f1edd0 -->
<!-- Made by build_listing.py. Don't edit it: change the note, then run the tool again. -->

# clients

3 notes, sorted by next.

| Note | stage | next |
|---|---|---|
| [Hill Café](hill-cafe.md) | found | 2027-01-05 |
| [Lakeside Bakery](lakeside-bakery.md) | draft sent | 2027-01-12 |
| [山田工務店](山田工務店.md) | waiting |  |
```

| Part | What it is |
|---|---|
| First line | The settings: which fields to show, which one to sort by, and a fingerprint of the file. The tool reads them again next time |
| Second line | A note to whoever opens the file |
| Title | The folder's name |
| Count | How many notes there are, and how they're sorted |
| Table | One line per note: its title as a link, then the chosen fields |

## What's in it

- **Every Markdown file directly in the folder**, except `README.md` and names that start with `_`.
- **The note's title:** its first top-level heading. If it has none, the `title` field. If that's missing too, the file's name.
- **The order:** by the chosen field. Dates and whole numbers sort by value, everything else by text. Notes without a value come last. Without a chosen field, the titles decide.
- **Never today's date.** The file changes only when a note does (R4.04).

## The rules

| Rule | Checked by |
|---|---|
| Nobody edits a listing by hand. The fingerprint shows it if someone did | [`build_listing.py`](../fsd/FSD-004-build-listing.md) |
| It's up to date | `build_listing.py` with `--check` |
| It leads to notes, never to another listing | [`check.py`](../fsd/FSD-006-check.md), rule `depth` |

Without Python, an agent can write the same table by hand. Instead of the two lines at the top, it writes one that says so. The tool then leaves that file alone, because it didn't make it.
