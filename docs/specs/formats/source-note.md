---
status: approved
approved-by: "@raju-h"
approved-on: 2026-12-23
owner: "@raju-h"
last-reviewed: 2026-12-23
---

# Source note format

A note about one source, such as an interview or an article, with the exact words you may quote later. A tool can check every one of them.

## An example

```markdown
---
kind: interview
year: 2026
---

# Dr Lee on stopping early

Why the sleep trial ended two weeks before its date.

> We stopped the trial in week six, not five
>
> [Lee interview, lines 3-4](../texts/lee-interview.txt#L3-L4)
```

It's a [note](listing.md#a-note) like any other. Only the quotes are special.

## A quote

A quote is a block quote (lines that start with `>`) in two parts: the words, then a link to where they are.

- **The link is the last paragraph**, with nothing else in it.
- **The link's text is for people.** Say what helps them find the place, such as a page or a minute: `[Lee interview, 12:40]`.
- **The link's address is for the tool.** It leads to a text file in the workspace. `#L3-L4` means lines 3 to 4, and `#L3` one line. GitHub uses the same form [[GitHub line links]](../../research/citations.md#github-line-links).
- **Without lines, the whole file is searched.** Add them for anything longer than a page, so that a reader can find the words too.

Quotation marks inside a normal paragraph aren't checked. If the words matter, give them a block quote in a source note.

## Leaving something out

Square brackets mark what isn't in the source: a gap, or a word of your own.

```markdown
> We stopped the trial […] because two people fell ill
>
> [Lee interview, lines 3-4](../texts/lee-interview.txt#L3-L4)
```

The words between the brackets have to be in the source, in this order. A quote with a gap always needs its lines. Otherwise the two halves could come from different ends of the file.

## What counts as the same words

| The same | Not the same |
|---|---|
| Line breaks and extra spaces | A changed, missing or added word |
| Curly and straight quotation marks, and the different dashes | Capital and small letters |
| `…` and three dots | Accents: *si* and *sí* |
| An accent stored as one character or as two | *ß* and *ss* |
| A word that the source splits with a hyphen at the end of a line | Half a word or number: *refundable* from *non-refundable*, *you can* from *you can't*, *5 %* from *1.5 %* |
| Spaces beside Chinese, Japanese, Thai, Lao, Khmer or Burmese characters, because these scripts don't put spaces between words | Spaces in every other script, Korean included |

## The source

- **It's a text file in the workspace**, in UTF-8: `.txt`, `.md` or similar. Captions work too (`.vtt` and `.srt`): the tool leaves out their numbers and times.
- **For a PDF, a Word file or a web page**, save its text beside it and cite the text.
- **Don't change the text afterwards.** The line numbers count on it.

## Where a source is needed

In a note, which is any Markdown file with a header, every block quote needs its source. Callouts such as `> [!NOTE]` are left out. In other files, such as a draft, a quote is checked if it has a source, and counted if it doesn't.

## Numbers from a table

> **Planned for v0.4.0** (R5.04). The form is fixed now, so that notes don't have to change later.

```markdown
Sales grew to [12.4](../data/results.csv#cell=14,3) million.
```

`#cell=14,3` means row 14, column 3. Both are counted from one, and the heading row is row 1. This form comes from RFC 7111 [[RFC 7111]](../../research/citations.md#rfc-7111). A calculated number shows its calculation, made from such links.

## What a check can't tell

The words are there, but is the quote fair? A sentence can be exact and still mislead without the one after it. That stays the job of the person at the gate.

[`verify_quotes.py`](../fsd/FSD-005-verify-quotes.md) does the check. Without Python, the agent opens the source and compares each quote by hand.
