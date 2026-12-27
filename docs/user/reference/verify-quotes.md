---
status: draft
type: reference
owner: "@raju-h"
last-reviewed: 2026-12-27
---

# Quote check

`verify_quotes.py` checks that every quote stands, word for word, in the text it names. It works in any language, changes nothing, and never uses the internet.

> **Not released yet.** The first release is planned as milestone M6 in the [roadmap](../../product/roadmap.md). For now, you get it by [downloading this repository](https://github.com/archiom-io/folderflow).

**Don't use a terminal?** Ask your agent: "Check the quotes in this folder with folderflow, and explain what you find."

## Write a quote it can check

Save the text of your source in the folder. Then end the quote with a link to it, and to its lines:

```markdown
> We stopped the trial in week six, not five
>
> [Lee interview, lines 3-4](../texts/lee-interview.txt#L3-L4)
```

`[…]` marks a gap, or words of your own. All the details are in the [source note format](../../specs/formats/source-note.md).

## Start it

It needs Python 3.11 or later, and nothing else.

```bash
python3 skills/folderflow/scripts/verify_quotes.py my-review
```

On Windows, start the line with `py` instead of `python3`. In place of `my-review`, name your own folder.

| Flag | What it does |
|---|---|
| `--file PATH` | Checks only this file, and every block quote in it needs a source. Name it from the top of your folder. You can repeat the flag |
| `--json` | Prints the result for a program instead of a person |
| `--allow-empty` | A folder without quotes is fine |
| `--include-templates` | Checks folders called `templates` or `presets` too |
| `--include-ignored` | Reads the files that git ignores too |
| `--version`, `--help` | Shows the version, or how to use the tool |

## Read the result

```text
sources/lee.md:10: `We stopped the trial in week five` isn't in texts/lee.txt on lines 3-4. The quote says `five`, the source says `six, not five, because two peo`.

1 finding. Checked 1 quote, 6 files.
```

The first line says: the quote on line 10 of `sources/lee.md` has a word that isn't in the source, and shows where the two part ways. The number the tool stops with is explained in [exit codes](exit-codes.md).

## What it finds

| Message | What to do |
|---|---|
| `The quote says … the source says` | Copy the words from the source again |
| `It's elsewhere in that file` | The words are right. Correct the line numbers in the link |
| `as whole words` | The quote begins or ends in the middle of a word or number, such as *refundable* from *non-refundable*. Quote the whole word |
| `after the words before the gap` | Put the parts in the same order as in the source |
| `needs the lines it comes from` | A quote with a gap has to name its lines, as in `#L12-L14` |
| `there are no words to look for` | Write the words above the link |
| `doesn't say where it's from` | End the quote with a link to its source, alone in the last paragraph |
| `names its own file as its source` | Link to the text that the words come from |
| `isn't there: there is no` | Correct the link, or put the missing file there |
| `is spelled differently from` | Use the same capital letters as the file's name |
| `is a web page` | Save the text of the page in your folder, and link to that |
| `is outside the workspace`, `only works on one computer` | Copy the file into the folder, and link to the copy |
| `can't be read as text` | It's a PDF or a Word file, for example. Save its text beside it, and link to that |
| `git ignores, so it wasn't read` | Add `--include-ignored` |
| `goes past the end`, `isn't a range of lines`, `isn't a line`, `doesn't name lines` | Correct the end of the link. `#L3` is one line, and `#L3-L4` is two |

## What counts as the same

Line breaks, curly or straight quotation marks and different dashes don't matter. Capital letters, accents, commas and every single word do. The [whole table](../../specs/formats/source-note.md#what-counts-as-the-same-words) is part of the format.

## What it doesn't check

- **Whether a quote is fair.** A sentence can be exact and still mislead without the one after it.
- **Quotation marks inside a paragraph.** Only block quotes count, the lines that start with `>`.
- **Quotes without a source in a file that has no header,** such as a draft. It counts them and says so. With `--file`, they're findings.

The exact rules are in the [spec of the quote check](../../specs/fsd/FSD-005-verify-quotes.md).
