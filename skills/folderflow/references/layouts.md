# Layouts

There are three ways to arrange a workspace. Read this when you design one without a preset, or when you make [a listing](#the-listing).

## Which one?

Ask what the person comes back to.

| They come back to | Layout | What's in it |
|---|---|---|
| The same steps, with new input each time | **Flow** | Numbered stages in `flow/`, and one folder per run in `runs/` |
| The same people, clients or things | **Registry** | A collection with one note for each, such as `clients/` |
| Sources, and what they say | **Sourcebook** | Source notes, the texts they quote, and notes on what was found |

Start with one. Add a second only if the work can't do without it. A weekly report for three clients is a flow. It becomes a registry too on the day the person wants to keep something about each client from week to week.

## The parts

```text
my-workspace/
├── AGENTS.md        the entry file: where to start
├── kit/             what stays the same: rules, style, templates
├── flow/            the stages, each with a BRIEF.md
├── runs/            one folder per run, with everything it made
└── clients/         a collection, only in a registry or a sourcebook
```

Leave out what the work doesn't need.

- **Kit:** one file for each subject, with a name that says what's in it, such as `kit/voice.md`. Write a rule once and link to it from wherever it's needed.
- **Templates** that get copied again and again go in `kit/templates/`. The tools skip that folder, because links in a template only work once it's copied.
- **Large files** such as footage stay where the person keeps them.

## Flow

- One folder per stage: two digits, a hyphen, and a word or two, such as `flow/02-script/`.
- A stage ends where the person stops to look, or where a mistake would be costly later. Three to six stages are enough for most work.
- Two steps that nobody checks in between are one stage.

## Registry

- One Markdown file for each client, lead or thing, all directly in the collection's folder.
- Each starts with a header. Choose two to four fields that answer "who's next?", such as `stage` and `next`:

```markdown
---
stage: draft sent
next: 2027-01-12
---

# Lakeside Bakery

Wants a new website before Easter. Prefers email.
```

**The header's rules:** one field per line, as `name: value`. Dates look like `2027-01-12`. Put quotes around a value that has a colon and a space in it, or that starts with a sign such as `[`, `#` or `-`. No tabs, and no field twice.

### The listing

`_listing.md` in the collection's folder is one table with a line per note, so that nobody has to open them all. A tool makes it from the notes. Name the folder, the fields to show and the one to sort by, with the path to this skill's folder in front:

```text
python3 scripts/build_listing.py FOLDER --collection clients --fields stage,next --sort next
```

Leave out `--sort` to sort by name. The listing remembers these settings. After that, `build_listing.py FOLDER` refreshes every listing. Below its first two lines, which are for the tool, it looks like this:

```markdown
# clients

2 notes, sorted by next.

| Note | stage | next |
|---|---|---|
| [Hill Café](hill-cafe.md) | found | 2027-01-05 |
| [Lakeside Bakery](lakeside-bakery.md) | draft sent | 2027-01-12 |
```

- Sort by the field that says what's due. Notes without a value come last. Never sort people by how good or promising they seem.
- Refresh it whenever a note's fields change, and never edit it. If it doesn't match the notes, the notes are right.
- Did someone edit a listing that the tool made? Then the tool leaves it alone and says so. Copy what they added into the note it belongs to, delete the listing, and make it again with the same settings. Tell the person where their words are now.
- If the tool can't run, write the same table by hand, with this as its first line: `<!-- Written by hand. -->`. The tool leaves such a file alone. To let the tool take over, check that the notes hold everything in it, rename it, and make a new one.
- Make it when there are notes to list. An empty folder needs none.

## Sourcebook

- `sources/` has one source note for each paper, interview or article.
- `texts/` holds the words themselves as plain text. For a PDF, a Word file or a web page, save its text there. Don't change a text afterwards, because quotes point to its lines.
- `findings/` has one note for each thing learned, with links to the source notes behind it.
- A quote is a block quote that ends in one link to the exact lines:

```markdown
> We stopped the trial in week six, not five
>
> [Lee interview, lines 3-4](../texts/lee-interview.txt#L3-L4)
```

For a single line, the link ends in `#L3`. `[…]` marks a gap in a quote. Everything else is word for word, and that includes its mistakes.
