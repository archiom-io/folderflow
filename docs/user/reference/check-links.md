---
status: draft
type: reference
owner: "@raju-h"
last-reviewed: 2026-12-24
---

# Link checker

`check_links.py` checks that every link in a folder of Markdown files leads somewhere. It changes nothing in that folder, and never uses the internet.

> **Not released yet.** The first release is planned as milestone M6 in the [roadmap](../../product/roadmap.md). For now, you get it by [downloading this repository](https://github.com/archiom-io/folderflow).

**Don't use a terminal?** Ask your agent: "Run folderflow's link checker on this folder, and explain what it finds."

## Start it

It needs Python 3.11 or later, and nothing else.

```bash
python3 skills/folderflow/scripts/check_links.py my-clients
```

On Windows, start the line with `py` instead of `python3`. In place of `my-clients`, name your own folder.

| Flag | What it does |
|---|---|
| `--graph FILE` | Also writes every file and every link to this JSON file. It has to be inside the folder, and the tool never replaces a file that it didn't make |
| `--json` | Prints the result for a program instead of a person |
| `--allow-empty` | A folder without Markdown files is fine |
| `--include-templates` | Checks folders called `templates` or `presets` too |
| `--include-ignored` | Reads the files that git ignores too |
| `--version`, `--help` | Shows the version, or how to use the tool |

## Read the result

```text
kit/offer.md:5: `prices.md` leads to nothing: there is no kit/prices.md.

1 finding. Checked 10 files, 13 links.
Not checked: 1 web link. The tools never use the network.
Skipped (git ignores it): media.
```

The first line says: in `kit/offer.md`, line 5, there's a link to `prices.md`, and that file doesn't exist. Then come the totals, and what the tool left out. The number it stops with is explained in [exit codes](exit-codes.md).

## What it finds

| Message | What to do |
|---|---|
| `leads to nothing` | Correct the link, or put the missing file there. A link starts from the folder of the file it's in |
| `is spelled differently from` | Use the same capital letters as the file's name. Some computers don't care, and others can't find the file |
| `leads to a section that isn't there` | Correct the part after `#`. It's the heading in lower case, with hyphens for spaces and without punctuation |
| `goes past the end` | The file has fewer lines than the link says |
| `isn't a range of lines` | Put the smaller number first, as in `#L12-L14` |
| `leads outside the workspace` | Copy the file into the folder. The link would break as soon as you move or share the folder |
| `only works on one computer` | Replace an address such as `C:\` with the way from this file |
| `this link is empty` | Say where it leads, or remove it |
| `there is no line that starts with` | A link such as `[our voice][voice]` needs a line `[voice]: kit/voice.md` somewhere in the same file |
| `starts here and never ends` | Close the code block with the same marks that opened it, or the comment with `-->` |
| `is written by this stage or a later one` | A stage can only read what's already there. Change what it reads, or the order of the stages |
| `isn't something that … writes` | Compare the name with the "Writes" section of that stage |
| `no earlier stage writes` | Correct the name. If it's a file that stays the same, make it a link |
| `this file isn't UTF-8 text` | Open the file, and save it again with the encoding UTF-8 |
| `this file is over 10 MB` | Split it, or keep it somewhere else |

The three messages about stages are only for [briefs](../../specs/formats/brief.md), the files that say what each stage reads and writes.

## What it doesn't check

- **Web pages and email addresses.** It counts them and says so.
- **Whether a link leads to the right file.** It only sees that there is one.
- **Links written as `[[name]]`.** Only some apps understand them, so it counts them.
- **Files that git ignores,** links to them, and whatever is behind a shortcut out of the folder.
- **Examples in code.** But text that's only indented by four spaces counts as text, so put examples in a fenced code block.

The exact rules are in the [spec of the link checker](../../specs/fsd/FSD-003-check-links.md).
