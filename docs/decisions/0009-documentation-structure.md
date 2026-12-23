---
status: accepted
date: 2026-12-15
decision-makers: "@raju-h"
---

# Keep all documents in the repository, sorted by the question they answer

## Context and Problem Statement

Someone new has to find out what we build, how each part behaves and how to take part. Where do these documents live, and how are they sorted? This is about R9.01 to R9.03, R9.10 and R9.11.

## Considered Options

- A `docs/` folder in the repository, sorted by question
- A wiki
- One long README

## Decision Outcome

Chosen option: "a `docs/` folder, sorted by question", because a change to the project and to its documents can then go through the same review.

| Question | Folder |
|---|---|
| What do we build, and why? | `docs/product/`, `docs/requirements/` |
| How does each part behave? | `docs/specs/`, `docs/architecture/` |
| Why did we decide that? | `docs/decisions/` |
| How do I take part? | `docs/contributing/`, `docs/engineering/` |
| Where does a claim come from? | `docs/research/` |
| How do I use it? | `docs/user/`, in four kinds of page |

Decision records use the headings of MADR, with one of our own: "Facts used". The [documentation map](../README.md) lists every page, and says which one wins when two disagree.

### Consequences

- Good, because the documents of an old version stay with that version.
- Good, because a script can check links, IDs and front matter.
- Bad, because there are many pages for a small project. The map and the [contribution guide](../../CONTRIBUTING.md) have to lead people past the ones they don't need.
- We'd think again if people kept asking what a page already answers.

## Facts used

- MADR gives decision records a common set of headings [[MADR]](../research/citations.md#madr).
- Diátaxis sorts user documents into tutorials, how-to guides, reference and explanation [[Diátaxis]](../research/citations.md#diataxis).
