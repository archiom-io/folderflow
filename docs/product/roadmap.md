---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-27
---

# Roadmap

folderflow is built in batches. Each batch ends at a check that must pass before the next one starts; milestones mark the points that matter to users and contributors. What each release contains is defined in the [PRD § 5](prd.md#5-scope-per-release).

## Where we are

| Goal | Progress | Batches done |
|---|---|---|
| v0.1.0, the first release | `████████░` | 8 of 9 |
| Everything planned, up to v0.4.0 | `████████░░░░░░░░░` | 8 of 17 |

- **Done last:** B8, the rule check, the run status and the run folders. Everything for milestone M5 is built. It counts as reached when M4 is.
- **Next:** B9, the release of v0.1.0, and part of it is done. On 2026-12-27 an AI agent led the `video` and `client-outreach` presets to their last stage with made-up material, and `research` got there before. The ZIP and the install steps are ready.
- **Still missing for the alpha (M4):** publishing the test version.

What each batch brought is [below](#batches). Smaller changes happen between batches: here are [all finished pull requests](https://github.com/archiom-io/folderflow/pulls?q=is%3Apr+is%3Amerged).

## About the dates

The dates are **targets, not promises**. They assume the owner reviews one batch a week from 2027-01-04, starting with the listing generator and the quote check (B7), and that each batch passes the first time. B7 and B8 were done before that week began, and the dates stay as they are. Two reviews a week would bring v0.1.0 to about 2027-01-15. Trials by people outside the project aren't included, because we can't predict how long those take.

The test version (M4) is planned for 2027-01-08 at the latest.

> **Changed on 2026-12-26.** Every date that was left moved: the alpha by four weeks, the others by five. v0.1.0 was planned for 2027-02-26. B2 to B6 were finished by 2026-12-26, so B7 can start in January instead of February. People outside the project now have less time to try the skill before v0.1.0. A preset that nobody from its field has tried says so.

> **Changed on 2026-12-23.** The earlier dates (v0.1.0 on 2027-04-30) came from an estimate of writing hours that proved far too high. Reviews set the pace, so the dates now follow them. The scope also grew: see [issue #1](https://github.com/archiom-io/folderflow/issues/1). The same day, v0.3.0 and v0.4.0 joined the plan ([issue #3](https://github.com/archiom-io/folderflow/issues/3)), and the dates of v0.1.0 and v0.2.0 stayed the same.

## Milestones

| Milestone | What it means | Target |
|---|---|---|
| **M1 Product defined** | Vision, PRD, personas, use cases, glossary, metrics, requirements and citations approved | Reached 2026-12-15. The wider scope was approved on 2026-12-23 |
| **M2 Contribution-ready** | Contribution guide, code of conduct, security policy, issue forms, PR template, rules for AI agents and all engineering standards published | Reached 2026-12-23 |
| **M3 Specs approved** | Architecture, file formats, CLI conventions, test plan, FSD-001 to FSD-007 and the first decision records approved | Reached 2026-12-23 |
| **M4 Alpha** | The skill and its first three presets work end to end by hand; link checker in CI | 2027-01-08 |
| **M5 Beta** | Rule validator, status and run folders working; listing generator and quote check done | 2027-01-15 |
| **M6 v0.1.0** | First public release: every v0.1.0 requirement met, with a ZIP to upload | **2027-01-22** |
| **M7 Evidence** | Evaluation against a single long prompt published, losses included | 2027-02-05 |
| **M8 v0.2.0** | Six more presets; offline viewer; measured listing split | **2027-02-19** |
| **M9 v0.3.0** | Six more presets, for creative work and planning | **2027-03-05** |
| **M10 v0.4.0** | Six more presets, for numbers and private papers; number check | **2027-03-19** |

Work on M9 and M10 starts only if the evaluation (M7) shows that the first presets help people. [Why](prd.md#presets).

## Batches

| Batch | Work | Status | Ends at |
|---|---|---|---|
| B1 | Product docs | Done 2026-12-15, wider scope 2026-12-23 ([#5](https://github.com/archiom-io/folderflow/pull/5)) | M1 |
| B2 | Contribution and engineering standards, including the form for proposing a preset and the rules for AI agents | Done 2026-12-23 ([#4](https://github.com/archiom-io/folderflow/pull/4)) | M2 |
| B3 | Specs and architecture | Done 2026-12-23 ([#6](https://github.com/archiom-io/folderflow/pull/6)) | M3 |
| B4 | Repository skeleton, toolchain, CI | Done 2026-12-24 ([#8](https://github.com/archiom-io/folderflow/pull/8), [#9](https://github.com/archiom-io/folderflow/pull/9)) | |
| B5 | Shared tool layer and link checker | Done 2026-12-24 ([#11](https://github.com/archiom-io/folderflow/pull/11)) | |
| B6 | The skill, version 1, with the `video`, `client-outreach` and `research` presets | Done 2026-12-26 ([#12](https://github.com/archiom-io/folderflow/pull/12), [#16](https://github.com/archiom-io/folderflow/pull/16)) | M4 |
| B7 | Listing generator and quote check | Done 2026-12-27 ([#19](https://github.com/archiom-io/folderflow/pull/19)) | |
| B8 | Rule validator, status, run folders | Done 2026-12-27 ([#21](https://github.com/archiom-io/folderflow/pull/21)) | M5 |
| B9 | Release v0.1.0 | Next | M6 |
| B10 | Offline viewer | Planned | |
| B11 | Evaluation | Planned | M7 |
| B12 | Six more presets: `podcast`, `writing`, `teaching`, `translation`, `family-history`, `job-search` | Planned | |
| B13 | Release v0.2.0 | Planned | M8 |
| B14 | Six more presets: `photography`, `music`, `design`, `marketing`, `events`, `grants` | Planned | |
| B15 | Release v0.3.0 | Planned | M9 |
| B16 | Number check, and six more presets: `data-analysis`, `records`, `support-answers`, `real-estate`, `document-review`, `household` | Planned | |
| B17 | Release v0.4.0 | Planned | M10 |

## Later

Candidates without a release. None is committed; each goes through the feature process first.

- **Other kinds of work.** Anyone can propose one through the [preset form](https://github.com/archiom-io/folderflow/issues/new?template=04-preset.yml).
- **Hook adapter** (R6.04): run the rule validator from an agent tool's hooks, as an optional adapter.
- **Branching walker:** deterministic routing between stages based on exit codes, with a person or model deciding only at judgment points. Branching is a known limit of this approach [[1]](../research/citations.md#1). We'd want evaluation data first.
- **Learnings step:** after a run, propose edits to a learnings file for a person to approve. Contexts that evolve from execution feedback have beaten strong baselines in research (+10.6% on agent benchmarks) [[4]](../research/citations.md#4). It would be tested as an evaluation arm first.

## How the dates are kept honest

The pull request that finishes a batch also updates this page: the batch's status with its date and its issue or pull request, the progress bars, what was done last and what's next. A test compares the bars with the table.

At each milestone we record when the review happened and update what's left. If v0.1.0 moves by more than two weeks, should-have work is cut before tests are.
