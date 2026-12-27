---
status: approved
approved-by: "@raju-h"
approved-on: 2026-12-27
owner: "@raju-h"
last-reviewed: 2026-12-27
---

# Move list format: `_adopt/move-list.md`

What adopt mode shows before it changes an existing folder: what would move, where to, and how to go back. Nothing moves until the person says yes.

## The folder

```text
_adopt/
├── move-list.md         the plan, for the person to read and approve
└── links-before.json    every file and every link, recorded before anything moves
```

`check_links.py` makes the second file with its [`--graph` flag](../fsd/FSD-003-check-links.md). Once the person is happy with the result, they can delete the whole folder.

## An example

```markdown
---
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
```

## The header

| Field | What it says |
|---|---|
| `backup` | Where the backup is: a copy of the folder, or a commit. Adopt mode doesn't start without it (R1.06) |
| `approved` | `no`, or `yes, 2027-01-04` with the day the person said yes |
| `finished` | The day the last check passed. From then on the list is history, and `check.py` no longer looks at it |

## The parts

| Part | Needed | What it holds |
|---|---|---|
| `## Moves` | Yes | One line per file or folder. A folder ends with a slash, and everything in it moves along. "Linked from" is for the person: it shows what else changes |
| `## Rewritten` | If there are any | Files whose text changes on purpose, such as an old readme that becomes the entry file. Their links aren't compared |
| `## Name clashes` | Yes | Files that would end up with the same name, and what to do about each. Or `None.` |
| `## Protected files` | Yes | What stays where it is. Or `None.` |
| `## How to go back` | Yes | The steps to get the old folder back, for someone who never opens a terminal |

Paths start from the top of the workspace and stand in `code`. If a name has a backtick in it, put two around it: ``` ``odd`name.txt`` ```. Files that aren't on the list stay where they are.

## Protected files

These never move, and are never renamed or converted (R10.04):

| Kind | Which files |
|---|---|
| Video | `.mp4` `.mov` `.m4v` `.mkv` `.avi` `.mxf` `.mts` `.m2ts` `.webm` `.braw` `.r3d` |
| Sound | `.wav` `.aif` `.aiff` `.mp3` `.m4a` `.flac` `.ogg` |
| Pictures | `.jpg` `.jpeg` `.png` `.heic` `.tif` `.tiff` `.gif` `.webp` `.svg` `.dng` `.cr2` `.cr3` `.nef` `.arw` `.raf` `.orf` `.rw2` `.xmp` |
| Editing projects | `.prproj` `.drp` `.fcpbundle` `.aep` `.kdenlive` `.osp` `.mlt` `.veg` `.als` `.logicx` `.flp` `.ptx` `.cpr` `.rpp` `.aup3` `.band` `.lrcat` `.cocatalog` `.psd` `.psb` `.ai` `.indd` `.xcf` `.kra` `.blend` `.afphoto` `.afdesign` `.afpub` |
| Whatever a project may need | Everything in the same folder as an editing project, and in the folders below it |
| What the person or a preset adds | Whatever the list or the entry file names under "Protected files" |

An added line starts with one of these in `code`: an ending such as `.pdf`, a folder such as `receipts/`, or a path to one file.

Editing apps expect files to stay where they were when they were imported [[OpenShot]](../../research/citations.md#openshot). We can't look inside a project to see which files it uses, so we leave everything around it alone.

## The rules

All of these are in [`check.py`](../fsd/FSD-006-check.md), rule `move-list`.

**Before the yes**

1. A backup is named.
2. Every "From" was there when the links were recorded.
3. No protected file is on the list.
4. No file gets a new name if a link such as `[[bakery]]` finds it by its name. Some note apps use these.
5. No two files end up with the same name, counting capital and small letters as the same.
6. Every new name works on Windows.
7. Nothing has moved yet.

**After the moves**

1. Every file is at its old place or its new one. None is gone.
2. Files other than Markdown still have the same size.
3. Every link leads to the item it led to before (R1.11). Existing isn't enough: a link that opens another client's note is worse than a broken one.
