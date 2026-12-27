---
status: draft
type: reference
owner: "@raju-h"
last-reviewed: 2026-12-27
---

# Listing generator

`build_listing.py` makes a table of the notes in a folder, such as one line per client, sorted by who is due next. You and your agent find the right note without opening them all. It never changes a note, and never uses the internet.

> **Not released yet.** The first release is planned as milestone M6 in the [roadmap](../../product/roadmap.md). For now, you get it by [downloading this repository](https://github.com/archiom-io/folderflow).

**Don't use a terminal?** Ask your agent: "Make a listing of my clients that shows the stage and the next date, sorted by date."

## Make a listing

It needs Python 3.11 or later, and nothing else.

```bash
python3 skills/folderflow/scripts/build_listing.py my-clients --collection clients --fields stage,next --sort next
```

On Windows, start the line with `py` instead of `python3`. In place of `my-clients`, name your own folder. `clients` is the folder in it that holds the notes, and `stage` and `next` are fields at the top of each note.

```text
Wrote clients/_listing.md: 3 notes.

0 findings. Checked 1 listing, 3 notes.
```

The new file `clients/_listing.md` looks like this:

| Note | stage | next |
|---|---|---|
| Hill Café | found | 2027-01-05 |
| Lakeside Bakery | draft sent | 2027-01-12 |
| 山田工務店 | waiting | |

Each name in it is a link to the note. What a note's fields may look like is in [notes, headers and listings](../../specs/formats/listing.md#the-header).

## Refresh your listings

A listing remembers its settings. So after a change in any note, this is enough for all of them:

```bash
python3 skills/folderflow/scripts/build_listing.py my-clients
```

To see whether they're up to date without changing anything, add `--check`.

| Flag | What it does |
|---|---|
| `--collection FOLDER` | Makes or refreshes the listing of this folder only |
| `--fields A,B` | The fields to show, with a comma between them |
| `--sort FIELD` | The field to sort by. Dates and whole numbers sort by value, and notes without one come last. Leave it out to sort by name |
| `--check` | Only says what's out of date. It writes nothing |
| `--json` | Prints the result for a program instead of a person |
| `--allow-empty` | A folder without notes or listings is fine |
| `--include-templates` | Includes folders called `templates` or `presets` |
| `--include-ignored` | Includes the files that git ignores |
| `--version`, `--help` | Shows the version, or how to use the tool |

## What it leaves alone

It only writes and deletes listings that it made itself, and that nobody has changed since. If all the notes of a folder are gone, it deletes the listing, and says so.

## What it finds

| Message | What to do |
|---|---|
| `is out of date` | Run the tool again without `--check` |
| `there is no listing here yet` | Run the command in the message |
| `somebody edited this listing by hand` | Put the change into the note. Then delete the listing, and run the command in the message |
| `wasn't made by the tool` | Rename the file, so that the tool can make its own |
| `something else has this name` | A folder, or a file with other capital letters, is in the way. Rename it |
| `this was skipped` | The listing is a shortcut, or git ignores it. The message says which, and what to do |
| `every note here was skipped` | The notes are there, but git ignores them, for example. Add `--include-ignored` if they should count |
| `no note here has a` | Check how the field is spelled |
| `is a date in other notes` | Write this date like the others, as in 2027-01-31 |
| `isn't a single line of text` | The field holds a list. Put quotes around it, or don't show it |
| ``isn't `name: value` ``, `needs quotes around it` | Correct the lines between the two `---` at the top of the note |
| `there are no notes here` | Check the folder's name. `README.md` and names that start with `_` don't count as notes |
| `this file isn't UTF-8 text` | Open the file, and save it again with the encoding UTF-8 |
| `can't be written`, `can't be deleted` | The message ends with the reason, such as a full disk |

If one note has a problem, the listing isn't written, so that you never get one with a note missing. The number the tool stops with is explained in [exit codes](exit-codes.md).

The exact rules are in the [spec of the listing generator](../../specs/fsd/FSD-004-build-listing.md).
