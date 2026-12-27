# Checks

What to check in a workspace, and how. Do this after setting one up, after adopt mode, and whenever someone has changed the folder by hand.

## Which tool does what

| Check | In this version |
|---|---|
| Every link leads somewhere, and every stage reads only what will be there | `check_links.py`, or by hand |
| The rules of the workspace, its runs and a move list | `check.py`, or by hand |
| Listings match their notes | `build_listing.py` with `--check`, or by hand |
| Quotes are exact | `verify_quotes.py`, or by hand |
| Where every run stands | `status.py`, or by hand, from the verdicts |

Run them like this, with the path to this skill's folder in front:

```text
python3 scripts/check_links.py FOLDER
python3 scripts/check.py FOLDER
python3 scripts/build_listing.py FOLDER --check
python3 scripts/verify_quotes.py FOLDER
```

The first two are for every workspace, the last two for one with listings or quotes. To check one draft, in which every block quote needs a source, add `--file` and its path from the top of the workspace.

On Windows it's `py` instead of `python3`.

| A tool stops with | That means |
|---|---|
| 0 | It found nothing wrong |
| 1 | It found something: fix what it lists, and run it again. Or there was nothing to check, such as no runs for `status.py`: say that, and don't call it a pass |
| 2 | It couldn't do its work. Nothing was checked |

It also says what it left out, such as web links and template folders. Pass that on to the person if it matters to them.

## By hand

Open the files and look. Don't answer from memory, even if you wrote them a minute ago.

### Links, if the tool can't run

- [ ] Every link in every Markdown file leads to a file or folder that exists, with the same capital letters.
- [ ] Every path in `code` under a brief's "Reads" is in `inputs/`, or an earlier stage writes it under exactly that name.

### The rules, if the tool can't run

- [ ] There's an `AGENTS.md` at the top. It leads into the workspace, and says what to say next time.
- [ ] The entry file and each brief are 4 KB (4,096 bytes) at most.
- [ ] Everything is behind one link from the entry file, or behind a listing and then a link.
- [ ] No other file repeats more than half of the entry file's lines.
- [ ] Every stage has a brief with Reads, Does, Writes and Gate, and each of them has a list. No two stages share a number.
- [ ] Every gate says who checks, and then what has to be true.
- [ ] What a stage writes is in its own folder of the run, or in its write scope.
- [ ] No two names in a folder differ only in capital letters or accents.
- [ ] No line or list item outside `runs/` still starts with `Fill in:`, apart from template folders.
- [ ] If there are runs: the first line of every verdict is `pass`, or `fail: ` and a reason, and no stage began before the one before it had passed.

### Listings, if the tool can't run

- [ ] Every note in the collection has its line, and every line leads to a note.
- [ ] The fields in the table are the ones in the notes.

### Quotes, if the tool can't run

For each quote, open the text it links to and compare it word by word:

- [ ] Every word is there, in the same order, in the lines that the link names.
- [ ] Capital letters, accents and numbers are the same. Line breaks and the shape of quotation marks don't matter.
- [ ] Every gap is marked with `[…]`, and what's left still means the same.

The tool can't tell whether a quote is fair. So with or without it, check that every gap leaves the meaning as it was. Never correct a quote from memory. Copy it from the source again.

## Say what you did

Tell the person three things, in plain words:

1. what a tool checked, and the result;
2. what you checked by hand;
3. what nobody checked.

If you did it all by hand, say: "I checked these by hand: … I couldn't check these: …" A check that didn't run hasn't passed.
