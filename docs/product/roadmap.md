---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-24
---

# Roadmap

folderflow is built in batches. Each batch ends at a check that must pass before the next one starts; milestones mark the points that matter to users and contributors. What each release contains is defined in the [PRD § 5](prd.md#5-scope-per-release).

The dates are **targets, not promises**. They assume the owner reviews one batch a week from 2027-01-25, starting with the shared tool layer and the link checker (B5), and that each batch passes the first time. Two reviews a week would bring v0.1.0 to about 2027-02-12. Trials by people outside the project aren't included, because we can't predict how long those take.

The specs (B3) and the repository skeleton (B4) were done three to four weeks early. We kept the later dates anyway: the skill itself comes next, and we don't know yet how long that takes.

> **Changed on 2026-12-23.** The earlier dates (v0.1.0 on 2027-04-30) came from an estimate of writing hours that proved far too high. Reviews set the pace, so the dates now follow them. The scope also grew: see [issue #1](https://github.com/archiom-io/folderflow/issues/1). The same day, v0.3.0 and v0.4.0 joined the plan ([issue #3](https://github.com/archiom-io/folderflow/issues/3)), and the dates of v0.1.0 and v0.2.0 stayed the same.

## Milestones

| Milestone | What it means | Target |
|---|---|---|
| **M1 Product defined** | Vision, PRD, personas, use cases, glossary, metrics, requirements and citations approved | Reached 2026-12-15. The wider scope was approved on 2026-12-23 |
| **M2 Contribution-ready** | Contribution guide, code of conduct, security policy, issue forms, PR template, rules for AI agents and all engineering standards published | Reached 2026-12-23 |
| **M3 Specs approved** | Architecture, file formats, CLI conventions, test plan, FSD-001 to FSD-007 and the first decision records approved | Reached 2026-12-23 |
| **M4 Alpha** | The skill and its first three presets work end to end by hand; link checker in CI | 2027-02-05 |
| **M5 Beta** | Rule validator, status and run folders working; listing generator and quote check done | 2027-02-19 |
| **M6 v0.1.0** | First public release: every v0.1.0 requirement met, with a ZIP to upload | **2027-02-26** |
| **M7 Evidence** | Evaluation against a single long prompt published, losses included | 2027-03-12 |
| **M8 v0.2.0** | Six more presets; offline viewer; measured listing split | **2027-03-26** |
| **M9 v0.3.0** | Six more presets, for creative work and planning | **2027-04-09** |
| **M10 v0.4.0** | Six more presets, for numbers and private papers; number check | **2027-04-23** |

Work on M9 and M10 starts only if the evaluation (M7) shows that the first presets help people. [Why](prd.md#presets).

## Batches

| Batch | Work | Ends at |
|---|---|---|
| B1 | Product docs | M1 |
| B2 | Contribution and engineering standards, including the form for proposing a preset and the rules for AI agents | M2 |
| B3 | Specs and architecture | M3 |
| B4 | Repository skeleton, toolchain, CI | |
| B5 | Shared tool layer and link checker | |
| B6 | The skill, version 1, with the `video`, `client-outreach` and `research` presets | M4 |
| B7 | Listing generator and quote check | |
| B8 | Rule validator, status, run folders | M5 |
| B9 | Release v0.1.0 | M6 |
| B10 | Offline viewer | |
| B11 | Evaluation | M7 |
| B12 | Six more presets: `podcast`, `writing`, `teaching`, `translation`, `family-history`, `job-search` | |
| B13 | Release v0.2.0 | M8 |
| B14 | Six more presets: `photography`, `music`, `design`, `marketing`, `events`, `grants` | |
| B15 | Release v0.3.0 | M9 |
| B16 | Number check, and six more presets: `data-analysis`, `records`, `support-answers`, `real-estate`, `document-review`, `household` | |
| B17 | Release v0.4.0 | M10 |

## Later

Candidates without a release. None is committed; each goes through the feature process first.

- **Other kinds of work.** Anyone can propose one through the [preset form](https://github.com/archiom-io/folderflow/issues/new?template=04-preset.yml).
- **Hook adapter** (R6.04): run the rule validator from an agent tool's hooks, as an optional adapter.
- **Branching walker:** deterministic routing between stages based on exit codes, with a person or model deciding only at judgment points. Branching is a known limit of this approach [[1]](../research/citations.md#1). We'd want evaluation data first.
- **Learnings step:** after a run, propose edits to a learnings file for a person to approve. Contexts that evolve from execution feedback have beaten strong baselines in research (+10.6% on agent benchmarks) [[4]](../research/citations.md#4). It would be tested as an evaluation arm first.

## How the dates are kept honest

At each milestone we record when the review happened and update what's left. If v0.1.0 moves by more than two weeks, should-have work is cut before tests are.
