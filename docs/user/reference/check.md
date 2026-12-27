---
status: draft
type: reference
owner: "@raju-h"
last-reviewed: 2026-12-27
---

# Rule check

`check.py` compares a workspace with folderflow's rules: is there an entry file, does every stage have a brief, did a run go on after a failed check? While you bring in an old folder, it checks the move list too. It changes nothing, and never uses the internet.

> **Not released yet.** The first release is planned as milestone M6 in the [roadmap](../../product/roadmap.md). For now, you get it by [downloading this repository](https://github.com/archiom-io/folderflow).

**Don't use a terminal?** Ask your agent: "Check this folder with folderflow's rules, and explain what you find."

## Start it

It needs Python 3.11 or later, and nothing else.

```bash
python3 skills/folderflow/scripts/check.py studio-channel
```

On Windows, start the line with `py` instead of `python3`. In place of `studio-channel`, name your own folder.

| Flag | What it does |
|---|---|
| `--json` | Prints the result for a program instead of a person |
| `--allow-empty` | A folder with nothing to check is fine |
| `--include-templates` | Checks folders called `templates` or `presets` too |
| `--include-ignored` | Reads the files that git ignores too |
| `--version`, `--help` | Shows the version, or how to use the tool |

## Read the result

```text
kit/voice.md:17: this gap isn't filled in yet: how the channel sounds, in three lines.
runs/2027-01-studio-tour/02-script/verdict.md: 03-clip-notes has begun, but 02-script failed its gate.

2 findings. Checked 15 files, 5 stages, 1 run.
```

The first line says: on line 17 of `kit/voice.md`, there's still a text to fill in. The second one says that the work went on although the script had failed its check. The number the tool stops with is explained in [exit codes](exit-codes.md).

## What it finds

### In the workspace

| Message | What to do |
|---|---|
| `there is no entry file` | Add an `AGENTS.md` at the top of the folder. Did you name the right folder? |
| `doesn't lead anywhere` | Add a "Where to go" section with links to `AGENTS.md` |
| `looks like a copy of AGENTS.md` | Replace the text of that file with the one line in the message, so that only one file has to be kept up to date |
| `and the limit is` | The file is too long to be read at every start. Move details into a file it links to |
| `only leads to other files` | Link to the real pages from the first list, without a second list between them |
| `this gap isn't filled in yet` | Write your own words in place of "Fill in" |
| `can't keep this next to` | Rename one of the two files |

### In the briefs

| Message | What to do |
|---|---|
| `this stage has no brief` | Add a `BRIEF.md` to the stage's folder |
| `nothing says what this stage` | Add the section that the message names |
| `the gate doesn't say who checks` | Start the list under "Gate" with one of the three lines in the message |
| `names no file or folder` | Add a link, or a path in `code` |
| `have the same number` | Give one of the two stages another number |
| `isn't in this brief's "Write scope"` | Allow the place there, or write to the stage's own folder |
| `is too wide` | Name the one folder the stage needs |

### In the runs

| Message | What to do |
|---|---|
| `the first line has to be` | Start the verdict with `pass`, or with `fail: ` and the reason |
| `failed its gate` | Go back to the stage that failed, and correct it first |
| `this stage passed, but` | The stage has a "pass", but something it should have made isn't there. Make it, or correct the brief |

### In a move list

These checks run when there is an `_adopt/move-list.md` without a `finished` date. How the whole thing works: [bring in an old folder](../how-to/adopt-a-folder.md).

| Message | What to do |
|---|---|
| `no backup is named` | Stop. Make a backup, and write down where it is |
| `isn't clear whether this list is approved` | Write `approved: no`, or `yes, ` and the date |
| `has moved, but the list isn't approved` | Something moved before you said yes. Put it back, or look at the list and approve it |
| `is protected` | Take the line off the list. The file stays where it is |
| `this line protects nothing yet` | Start the line with a folder, an ending or a file in `code` |
| `would both end up as` | Give one of the two files another name |
| `can't get a new name` | A note finds the file by its name. Keep the name, or change that link first |
| `won't work on Windows` | Pick a name without the part in the message |
| `this file is gone` | Look for it in the backup |
| `Compare it with the backup` | A file has another size or other links than before. Copy the old one back if nobody meant to change it |
| `so it should lead to` | Correct the link. It leads to another file than before the moves, or to nothing |
| `nothing says which files and links there were` | Record them with the [link checker](check-links.md) before anything moves |

**Did it say that only two rules ran?** Then nothing on the list has moved yet. The other rules start when the first file has moved.

## What it doesn't check

- **Whether the work is good.** It sees that a script passed its check, not that the script is worth filming.
- **Who changed a file.** If a stage wrote to a place it shouldn't, only a person can notice.
- **Links, quotes and listings.** For those, there's the [link checker](check-links.md), the [quote check](verify-quotes.md) and the [listing generator](build-listing.md).
- **What's inside a video, a picture or a PDF.** After a move, it compares their size only.
- **Two files that only swapped names,** if nothing else on the list has moved. It can't tell that from a list nobody has started on.

The exact rules are in the [spec of the rule check](../../specs/fsd/FSD-006-check.md).
