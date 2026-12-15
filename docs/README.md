---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-15
---

# Documentation map

Where everything is, and which document wins when two disagree.

## Product: what we build and why

| Document | Answers |
|---|---|
| [Vision](product/vision.md) | Why folderflow exists, and what it is not |
| [PRD](product/prd.md) | What each release contains, for whom, and how we'll know it works |
| [Personas](product/personas.md) | Who we design for |
| [Use cases](product/use-cases.md) | What those people do with it, step by step |
| [Glossary](product/glossary.md) | The words folderflow uses |
| [Success metrics](product/success-metrics.md) | How success is measured |
| [Roadmap](product/roadmap.md) | Milestones and planned dates |

## Requirements: what must be true

| Document | Answers |
|---|---|
| [Requirements](requirements/requirements.md) | Every requirement, its priority, release and check |
| [Traceability](requirements/traceability.md) | Which spec, tests and release cover each requirement |

## Research

| Document | Answers |
|---|---|
| [Citations](research/citations.md) | Every outside source our claims rely on |

## Coming next

| Folder | What goes there | Milestone |
|---|---|---|
| `contributing/`, `engineering/`, `templates/` | How to contribute, our coding and writing standards, issue and PR rules | M2 |
| `specs/`, `architecture/`, `decisions/` | Functional specs (FSDs), file formats, architecture, decision records | M3 |
| `user/` | Tutorials, how-to guides, reference and explanations | M4 onward |

## When documents disagree

1. **Glossary** wins on what a word means.
2. **Requirements** win on what must be true. The PRD summarises them.
3. **Specs (FSDs)** win on exact behaviour, once written.
4. **Citations** win on what a source says.

If you find a conflict, open an issue. The fix goes into the document that wins, and the others link to it.

## Front matter

Every document starts with `status` (`draft`, `approved` or `superseded`), `owner` and `last-reviewed`. A document is `approved` only after its owner signs it off at a milestone; approved documents also carry `approved-by` and `approved-on`. Changing an approved document starts with an issue.
