---
preset: research
layout: sourcebook
for: Researchers, students and other people who write from sources
reviewed-by: nobody yet
reviewed-on: not yet
tried-by: nobody yet
personal-data: yes
---

# Research

Turns papers, interviews and other sources into a text in which every claim leads to a finding, and every finding to its source. The person decides what counts, and answers for the text.

## Sources

- [The flow diagram for systematic reviews](https://www.prisma-statement.org/prisma-2020-flow-diagram), from PRISMA: what was found, what was left out, and why
- [A standard folder for a research project](https://www.projecttier.org/tier-protocol/protocol-4-0/), from Project TIER

## Check first

- The rules of the university, the journal or whoever gets the text: may AI help, and how do you have to say so? For medical journals, start with [what their editors recommend](https://www.icmje.org/recommendations/browse/artificial-intelligence/). They don't accept AI as an author, and they want to know which tool was used and what for.
- If people were interviewed: did they agree that an AI tool may read what they said? Ask whoever approved the study.

## Ask

1. What's your question, in one sentence?
2. What do you want to end up with: a review, a chapter, a talk? For whom, and how long?
3. What counts as in, and what's out? Think of the subject, years, languages and kinds of study.
4. Which citation style do you use?
5. Where are your papers, interviews and data now?
6. Do any of them name people who should stay private?

## Sets up

- `sources/`, with one note for each source. Once there are notes, make the listing `sources/_listing.md` with the fields `kind`, `year` and `decision`, sorted by `year`.
- `texts/`, with the plain text of each source.
- `findings/`, with one note for each thing learned. Once there are notes, make the listing `findings/_listing.md` with the field `strength`, sorted by name.
- `data/`, for raw data, if there is any.
- `runs/`

If the interviews and sources name nobody who should stay private, still keep the "Private data" part of the entry file: notes about living people are personal data too.

## Protected files

- `data/`: raw data stays as it came. Work on a copy.
- `texts/`: quotes point to lines in these files, so they never change.
- `.pdf`: papers keep their names, because reference managers may look for them.

## Limits

It doesn't judge whether a study is good, and doesn't analyse data. It doesn't add a source nobody has opened. It gives no medical or legal advice, whatever the papers say.
