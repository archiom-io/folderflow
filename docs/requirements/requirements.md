---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-24
---

# Requirements

Every requirement folderflow must meet, each with how it's checked. IDs never change meaning; a replaced requirement is marked, not reused.

- **Priority:** **M** must (in v0.1.0) · **S** should · **L** later (after v0.2.0).
- **Release:** the version that first meets it. See [PRD § 5](../product/prd.md#5-scope-per-release).
- How each requirement maps to specs, tests and releases: [traceability](traceability.md). Terms: [glossary](../product/glossary.md).
- New or changed requirements come through the [feature lifecycle](../contributing/feature-lifecycle.md). Added on 2026-12-23: R1.11, R2.08 and R10.01–R10.12 through [issue #1](https://github.com/archiom-io/folderflow/issues/1), R9.14 and R9.15 through [issue #2](https://github.com/archiom-io/folderflow/issues/2), and R4.04, R5.04 and R10.13–R10.16 through [issue #3](https://github.com/archiom-io/folderflow/issues/3), which also extended R10.04. Corrected on 2026-12-24 through [issue #7](https://github.com/archiom-io/folderflow/issues/7): in R1.05, every gate leaves a verdict, also when a person decides.

## R1. The method (what the skill teaches an agent)

| ID | Requirement | Priority | Release | Check |
|---|---|---|---|---|
| R1.01 | The entry file routes and holds no content. It fits a fixed budget we set in ADR-0005. | M | v0.1.0 | `check.py` size rule |
| R1.02 | Routers are **one level deep**: a router links to content, never to another router that only links further. | M | v0.1.0 | `check.py` depth rule |
| R1.03 | Every stage has a brief with four parts: what it reads, what it does, what it writes, how its output is checked. | M | v0.1.0 | `check.py` brief rule |
| R1.04 | A brief may also state where the stage is allowed to write (its write scope). If stated, it's checked. | S | v0.1.0 | `check.py` write-scope rule |
| R1.05 | Every stage ends at a gate. Every gate leaves a verdict whose **first line is the verdict alone** (`pass` or `fail: <reason>`). | M | v0.1.0 | `check.py` verdict rule |
| R1.06 | Adopt mode **stops before its first step** until a backup or commit is named, and the approval screen shows how to restore. | M | v0.1.0 | test of the adopt guide's ordering; walkthrough |
| R1.07 | Before any rename or copy, a case-folded collision check runs. A collision is shown at approval, never resolved silently. | M | v0.1.0 | `check.py` collision rule + test on case-insensitive fixture |
| R1.08 | Single source: a second tool's entry file is a one-line pointer file, never a copy. | M | v0.1.0 | `check.py` duplicate-entry rule |
| R1.09 | The skill stays vendor-neutral. Tool-specific wiring lives in optional adapters. | M | v0.1.0 | review rule; no agent vendor named in `skills/folderflow/` outside `adapters/`. A preset may name the publisher of a source (R10.03) |
| R1.10 | Every rule in prose says why it isn't enforced by code, or it is enforced by code. | M | v0.1.0 | ADR-0006 table, reviewed each release |
| R1.11 | After adopt mode moves files, every rewritten link is checked against the approved move list: it must lead to the item it led to before, not just to something that exists. | M | v0.1.0 | `check.py` move-list rule; a fixture whose link opens the wrong item fails |

## R2. Tooling: shared behaviour

| ID | Requirement | Priority | Release | Check |
|---|---|---|---|---|
| R2.01 | **Fail closed**: missing root, non-directory root, unknown flag, flag without value, extra arguments → usage message and non-zero exit. Never "0 checked, pass". | M | v0.1.0 | `tests/test_common.py`, on every tool |
| R2.02 | A check that examined nothing is a failure unless `--allow-empty` is given. | M | v0.1.0 | test |
| R2.03 | Standard library only; runs on Python 3.11 and every later version still receiving security fixes. | M | v0.1.0 | CI matrix |
| R2.04 | Inside a git repo, files git ignores are skipped. Tracked files are always checked. Outside git, nothing changes. | M | v0.1.0 | tests with and without git |
| R2.05 | Template folders are skipped by default (their links resolve only once copied), and a flag includes them. | M | v0.1.0 | self-check of our own repo exits 0 |
| R2.06 | Text handling is Unicode-correct: non-Latin quotes, names with spaces or non-ASCII characters, any punctuation style. | M | v0.1.0 | fixtures in ≥3 scripts (CJK, Spanish, German) |
| R2.07 | Output is stable and machine-readable on request (`--json`), so CI and hooks can consume it. | S | v0.1.0 | test |
| R2.08 | No tool reads, lists or writes anything outside the workspace folder, including through shortcuts (symbolic links). Whatever it skips, it reports. | M | v0.1.0 | test with a shortcut that points outside |

## R3. Tooling: link and path checker

| ID | Requirement | Priority | Release | Check |
|---|---|---|---|---|
| R3.01 | Checks Markdown links and brief input paths resolve, relative to the file. | M | v0.1.0 | tests |
| R3.02 | Finds links in headings, and ignores links inside code fences of any fence length. | M | v0.1.0 | tests |
| R3.03 | Can write the link graph for other tools. | S | v0.1.0 | test |

## R4. Tooling: listing generator

| ID | Requirement | Priority | Release | Check |
|---|---|---|---|---|
| R4.01 | Generates a collection's listing from note titles and frontmatter. Generated files are marked and never hand-edited. | M | v0.1.0 | test + `--check` mode exits 1 on drift |
| R4.02 | Warns when a listing exceeds its budget. Splitting is off by default and measured before it becomes a default (R1.02). | S | v0.2.0 | test; eval arm E4 |
| R4.03 | Removes only stale files it generated itself; reports, never deletes, anything hand-written. | M | v0.1.0 | test |
| R4.04 | A listing can show chosen fields from each note's frontmatter, such as a stage or a next date, and sort by one of them. It never contains today's date, so it changes only when a note does. | M | v0.1.0 | test: sorts by date, and the file stays the same when only the day changes |

## R5. Tooling: quote check and number check

| ID | Requirement | Priority | Release | Check |
|---|---|---|---|---|
| R5.01 | Every quote in a note is found in its cited source, in order. | M | v0.1.0 | tests |
| R5.02 | Rejects malformed citations, such as a range whose end comes before its start. | M | v0.1.0 | test |
| R5.03 | Unicode-correct matching (R2.06), with no false pass on invented non-Latin quotes. | M | v0.1.0 | tests |
| R5.04 | A number taken from a table points to its file, row and column, and a tool confirms it's there. A calculated number shows its calculation. | L | v0.4.0 | tests on a table; a changed number fails |

## R6. Tooling: validator, status, runs

| ID | Requirement | Priority | Release | Check |
|---|---|---|---|---|
| R6.01 | `check.py` enforces every rule whose check names it, and exits non-zero on any violation. | M | v0.1.0 | pass + fail fixture per rule |
| R6.02 | `status.py` reports, read-only, where each pipeline stands, from files and verdicts only. | M | v0.1.0 | test |
| R6.03 | Each run writes only to its own `runs/<id>/` folder, holding an inputs list with hashes, the outputs and the verdicts. | S | v0.1.0 | test |
| R6.04 | An optional hook adapter runs `check.py` from an agent's tool hooks. | L | later | manual test; first re-check how the target agent's hooks block a tool call |

## R7. Viewer

| ID | Requirement | Priority | Release | Check |
|---|---|---|---|---|
| R7.01 | Draws one or more workspaces as one graph in a single HTML file that **works offline** (no CDN). | S | v0.2.0 | test: no `http` script src in output |
| R7.02 | Node IDs stay unique across merged workspaces; links to PDF pages and odd file names survive. | S | v0.2.0 | tests |

## R8. Project quality

| ID | Requirement | Priority | Release | Check |
|---|---|---|---|---|
| R8.01 | Tests and CI exist from the first commit of code. | M | v0.1.0 | CI green |
| R8.02 | The skill passes the Agent Skills validator, and `SKILL.md` stays under 500 lines. | M | v0.1.0 | `skills-ref validate`; `wc -l` |
| R8.03 | **The skill exists in exactly one folder.** Distribution manifests point at it and never copy it. | M | v0.1.0 | CI: no second `SKILL.md` with the same name |
| R8.04 | Every factual claim in docs carries a citation to a public source. | M | v0.1.0 | review; link check |
| R8.05 | Originality: every file is written for this project, and a local originality check passes before each release. | M | v0.1.0 | release checklist |
| R8.06 | An evaluation suite measures folderflow against a single long prompt, across ≥2 model families, and the results are published including losses. | S | v0.2.0 | `evals/RESULTS.md` |

## R9. Documentation and contribution process

| ID | Requirement | Priority | Release | Check |
|---|---|---|---|---|
| R9.01 | A PRD defines the problem, users, scope per release and success metrics, and each functional item links to R-IDs. | M | v0.1.0 | owner review at milestone M1 |
| R9.02 | Each v0.1 component has an approved FSD before its code batch starts. Each behaviour statement there is testable and mapped to a test. | M | v0.1.0 | batch entry rule; traceability |
| R9.03 | Every R-ID traces to an FSD section, at least one test, and the release it shipped in. Gaps fail CI. | M | v0.1.0 | generated `traceability.md` |
| R9.04 | A documented feature lifecycle (idea → issue → requirement → FSD → decision → PR → review → release) is the only path for new features. | M | v0.1.0 | `feature-lifecycle.md` exists; PR template asks for R-IDs |
| R9.05 | Issues are opened through forms (bug, feature, docs); blank issues are off; questions are routed to SUPPORT. | M | v0.1.0 | `.github/ISSUE_TEMPLATE/` forms present and valid |
| R9.06 | Every PR uses the template checklist; CODEOWNERS routes review. | M | v0.1.0 | PR template and CODEOWNERS present |
| R9.07 | Commit titles follow Conventional Commits 1.0.0 and carry a DCO sign-off. CI rejects ones that don't. | S | v0.1.0 | `tools/check_commits.py` |
| R9.08 | Releases follow SemVer 2.0.0; the changelog follows Keep a Changelog 1.1.0 with an `[Unreleased]` section. | M | v0.1.0 | release checklist |
| R9.09 | Coding, testing, docs, git, review, done, release, dependency and security standards are written down, and each is linked from CONTRIBUTING. | M | v0.1.0 | each standard exists in `docs/engineering/` and is linked from CONTRIBUTING |
| R9.10 | User docs are split into the four Diátaxis types, and every page declares its type. | S | v0.1.0 | front-matter test |
| R9.11 | Each significant decision is a numbered decision record in `docs/decisions/`. | M | v0.1.0 | file naming test |
| R9.12 | CI actions are pinned to full commit SHAs and run with least-privilege tokens. | S | v0.1.0 | workflow lint |
| R9.13 | Credit: the developer (Raju H, @raju-h, `buildwithraju.dev`) and the company (Archiom, `archiom.io`) appear in NOTICE, CITATION.cff, the README, GOVERNANCE and the repo About field. Promotion stays project-related and modest: no ads in issues or other people's repos. | S | v0.1.0 | review against [[GitHub AUP]](../research/citations.md#github-aup) before v0.1.0; `CITATION.cff` has the required keys [[CFF]](../research/citations.md#citation-file-format) |
| R9.14 | The rules for AI agents live in one `AGENTS.md`, and any other tool's entry file only points to it. A person reads, signs off and answers for every change, and the pull request names the AI tools that helped. | M | v0.1.0 | repo rules test: `CLAUDE.md` is one line, and the PR template asks for the tools |
| R9.15 | `main` changes only through pull requests, each merged as one commit after a maintainer's approval. It can't be force-pushed or deleted. Branch names and rules, and any exception, are written down. | M | v0.1.0 | the active ruleset, read back from GitHub before each release; `git-workflow.md` |

## R10. Presets and people who don't code

| ID | Requirement | Priority | Release | Check |
|---|---|---|---|---|
| R10.01 | The skill ships **presets**: ready-made workspaces, each for one kind of work, built only from the three layouts. v0.1.0 ships three, one per layout: `video` (flow), `client-outreach` (registry) and `research` (sourcebook). | M | v0.1.0 | the three folders exist; a workspace made from each passes the validator and the cold-start test |
| R10.02 | A preset is read only when chosen. `SKILL.md` names each one in a single line and links straight to it. Each preset fits a size budget set in ADR-0005. | M | v0.1.0 | repo rules test |
| R10.03 | Every preset names the published sources its steps come from and the person who reviewed it. A preset no person has reviewed doesn't ship. One that nobody from the field has tried says so. | M | v0.1.0 | header test; release checklist |
| R10.04 | Adopt mode never moves, renames or converts a protected file: media, any file another app's project depends on (video editors, photo catalogues, audio projects), or any kind a preset adds, such as receipts, contracts or raw data. It lists them and leaves them in place. | M | v0.1.0 | `check.py` rejects a move list that touches a protected file, including a kind that only a preset names; walkthrough with a stand-in video project |
| R10.05 | The skill works without Python. Where a tool can't run, the agent does that check by hand if it can, and reports which checks were not run. It never reports them as passed. | M | v0.1.0 | cold-start test on a machine without Python |
| R10.06 | Every release includes one ZIP a person can upload in an agent app, with the skill folder at its root. | M | v0.1.0 | release workflow test; one manual upload |
| R10.07 | No preset scores, ranks or filters people, grades students, handles patient records, or gives legal, medical, tax or investment advice. None sends anything or collects leads by scraping. | M | v0.1.0 | preset review checklist |
| R10.08 | A preset that holds other people's personal data says so in its entry file, and says how to keep it out of public places. | M | v0.1.0 | header test |
| R10.09 | Setting up, running and recovering a workspace needs no terminal, git or code. A plain copy of the folder counts as the backup. Set-up ends with the exact sentence to say next time. | M | v0.1.0 | walkthrough by someone who doesn't use a terminal |
| R10.10 | Above a size set in FSD-007, a run record stores a file's size and modified date instead of its content hash, and says so. | S | v0.1.0 | test |
| R10.11 | Anyone can propose a preset through its own issue form and a written checklist. | S | v0.1.0 | form is valid; checklist exists |
| R10.12 | A second set of six presets: `podcast`, `writing`, `teaching`, `translation`, `family-history` and `job-search`. | S | v0.2.0 | same checks as R10.01–R10.03, R10.07, R10.08 and R10.13 |
| R10.13 | Every preset lists the outside rules to check before work starts, with a link to each, or says there are none. Examples: email law, a funder's rule on AI, a client's consent. | M | v0.1.0 | header test |
| R10.14 | A third set of six presets, for creative work and planning: `photography`, `music`, `design`, `marketing`, `events` and `grants`. | L | v0.3.0 | same checks as R10.12 |
| R10.15 | A fourth set of six presets, for numbers and private papers: `data-analysis`, `records`, `support-answers`, `real-estate`, `document-review` and `household`. | L | v0.4.0 | same checks as R10.12; a lawyer has reviewed `document-review`, and a bookkeeper or accountant `records` |
| R10.16 | A preset for private papers, such as `household`, records what a document is, where it is and when to look at it again. It never stores account numbers, ID numbers or passwords. | L | v0.4.0 | header test; a note with a card number fails |
