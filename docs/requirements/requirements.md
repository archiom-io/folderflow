---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-15
---

# Requirements

Every requirement folderflow must meet, each with how it's checked. IDs never change meaning; a replaced requirement is marked, not reused.

- **Priority:** **M** must (in v0.1.0) · **S** should · **L** later.
- **Release:** the version that first meets it. See [PRD § 5](../product/prd.md#5-scope-per-release).
- How each requirement maps to specs, tests and releases: [traceability](traceability.md). Terms: [glossary](../product/glossary.md).
- New or changed requirements come through the feature process, which arrives with the contribution docs.

## R1. The method (what the skill teaches an agent)

| ID | Requirement | Priority | Release | Check |
|---|---|---|---|---|
| R1.01 | The entry file routes and holds no content. It fits a fixed budget we set in ADR-0005. | M | v0.1.0 | `check.py` size rule |
| R1.02 | Routers are **one level deep**: a router links to content, never to another router that only links further. | M | v0.1.0 | `check.py` depth rule |
| R1.03 | Every stage has a brief with four parts: what it reads, what it does, what it writes, how its output is checked. | M | v0.1.0 | `check.py` brief rule |
| R1.04 | A brief may also state where the stage is allowed to write (its write scope). If stated, it's checked. | S | v0.1.0 | `check.py` write-scope rule |
| R1.05 | Every stage ends at a gate. A non-human gate leaves a verdict whose **first line is the verdict alone** (`pass` or `fail: <reason>`). | M | v0.1.0 | `check.py` verdict rule |
| R1.06 | Adopt mode **stops before its first step** until a backup or commit is named, and the approval screen shows how to restore. | M | v0.1.0 | test of the restructure guide's ordering; walkthrough |
| R1.07 | Before any rename or copy, a case-folded collision check runs. A collision is shown at approval, never resolved silently. | M | v0.1.0 | `check.py` collision rule + test on case-insensitive fixture |
| R1.08 | Single source: a second tool's entry file is a one-line pointer file, never a copy. | M | v0.1.0 | `check.py` duplicate-entry rule |
| R1.09 | The skill stays vendor-neutral. Tool-specific wiring lives in optional adapters. | M | v0.1.0 | review rule; no vendor names in `skills/folderflow/` outside `adapters/` |
| R1.10 | Every rule in prose says why it isn't enforced by code, or it is enforced by code. | M | v0.1.0 | ADR-0006 table, reviewed each release |

## R2. Tooling: shared behaviour

| ID | Requirement | Priority | Release | Check |
|---|---|---|---|---|
| R2.01 | **Fail closed**: missing root, non-directory root, unknown flag, flag without value, extra arguments → usage message and non-zero exit. Never "0 checked, pass". | M | v0.1.0 | `tests/cli/` |
| R2.02 | A check that examined nothing is a failure unless `--allow-empty` is given. | M | v0.1.0 | test |
| R2.03 | Standard library only; runs on Python 3.11 and every later version still receiving security fixes. | M | v0.1.0 | CI matrix |
| R2.04 | Inside a git repo, files git ignores are skipped. Tracked files are always checked. Outside git, nothing changes. | M | v0.1.0 | tests with and without git |
| R2.05 | Template folders are skipped by default (their links resolve only once copied), and a flag includes them. | M | v0.1.0 | self-check of our own repo exits 0 |
| R2.06 | Text handling is Unicode-correct: non-Latin quotes, names with spaces or non-ASCII characters, any punctuation style. | M | v0.1.0 | fixtures in ≥3 scripts (CJK, Spanish, German) |
| R2.07 | Output is stable and machine-readable on request (`--json`), so CI and hooks can consume it. | S | v0.1.0 | test |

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

## R5. Tooling: quote verifier (knowledge from sources)

| ID | Requirement | Priority | Release | Check |
|---|---|---|---|---|
| R5.01 | Every quote in a note is found in its cited source, in order. | M | v0.1.0 | tests |
| R5.02 | Rejects malformed citations, such as a range whose end comes before its start. | M | v0.1.0 | test |
| R5.03 | Unicode-correct matching (R2.06), with no false pass on invented non-Latin quotes. | M | v0.1.0 | tests |

## R6. Tooling: validator, status, runs

| ID | Requirement | Priority | Release | Check |
|---|---|---|---|---|
| R6.01 | `check.py` enforces R1.01–R1.08 and exits non-zero on any violation. | M | v0.1.0 | pass + fail fixture per rule |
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

