---
status: approved
approved-by: "@raju-h"
approved-on: 2026-12-15
owner: "@raju-h"
last-reviewed: 2026-12-15
---

# Product requirements document (PRD)

| | |
|---|---|
| Product | folderflow |
| Status | Approved by the owner on 2026-12-15 (milestone M1). Changes now go through an issue |
| Owner | Raju H ([@raju-h](https://github.com/raju-h)) for [Archiom](https://archiom.io) |
| Covers | v0.1.0 and v0.2.0, with later items listed |

Terms are defined in the [glossary](glossary.md). Requirement IDs (R-IDs) point to [requirements](../requirements/requirements.md). Sources are in [citations](../research/citations.md).

## 1. Problem

**One line:** stop re-explaining your work to AI; write it down once as folders, and any agent that supports Agent Skills can run it, step by step, while you stay in charge.


People who repeat multi-step work with an AI agent have two common options. One long prompt is opaque and fragile. Orchestration code needs a developer and hides the intermediate work. Neither lets the owner of the process see its state, correct a step and rerun it without code. The [vision](vision.md) has the full statement.

## 2. Goals and non-goals

**Goals:**
- **G1:** Turn a described process or an existing folder into a workspace that an agent with no memory can operate from the files alone (the cold-start test).
- **G2:** Make every step's output a plain file a person can inspect and edit, with a gate before the next step.
- **G3:** Check every mechanically checkable rule with a tool. Fail closed.
- **G4:** Work with any agent that reads Agent Skills, with only standard Python for the tools.
- **G5:** Measure folderflow against a single long prompt and publish the results, losses included.

**Non-goals:** real-time multi-agent loops, multi-user serving, a runtime, server or database, automatic branching, sending anything on the user's behalf (email, messages, posts, payments), and vendor-specific features in the core. See [vision § What folderflow is not](vision.md#what-folderflow-is-not).

## 3. Users

Four personas: P1 Maya (repeat-process owner), P2 Dev (repo maintainer), P3 Ana (source-driven researcher), P4 Sam (contributor). See [personas](personas.md).

## 4. Use cases

UC-01 to UC-10 in [use cases](use-cases.md). v0.1.0 fully supports UC-01 to UC-06 and UC-08 to UC-10. UC-07 (growing a collection past its budget) arrives in v0.2.0 with R4.02, once splitting has been measured.

## 5. Scope per release

| Release | Contains | Requirement set |
|---|---|---|
| **v0.1.0** | The skill (new mode and adopt mode, three layouts); link checker; listing generator; quote check; rule validator; status; run folders; full project and contribution docs | every **M** (must) requirement, plus the **S** ones built before release: R1.04, R2.07, R3.03, R6.03, R9.07, R9.10, R9.12, R9.13 (46 in all) |
| **v0.2.0** | Offline workspace viewer; published evaluation; measured listing split | the remaining **S** requirements: R4.02, R7.01, R7.02, R8.06 |
| **Later** | Hook adapter for agent tools (R6.04); candidates from [roadmap § Later](roadmap.md#later) | **L** requirements, plus new ones through the feature process |

Version numbers follow Semantic Versioning. While the version is 0.y.z the public interface may still change [[SemVer]](../research/citations.md#semver).

## 6. Functional overview

Each capability lists the requirements that define it. Behaviour is specified in detail in the FSDs, written in the specs batch.

| # | Capability | What it does | R-IDs |
|---|---|---|---|
| F1 | Workspace method | Teaches the agent to design or adopt a workspace: entry file, stages, briefs, gates, kit, layouts, one-level routing, single source | R1.01–R1.09 |
| F2 | Shared tool behaviour | Every tool validates its arguments, fails closed, skips git-ignored files, handles any language, and offers JSON output | R2.01–R2.07 |
| F3 | Link checker | Every link and brief input path resolves; headings checked; code fences ignored; link graph on request | R3.01–R3.03 |
| F4 | Listing generator | Generates listings, reports drift and over-budget listings, removes only its own stale files | R4.01–R4.03 |
| F5 | Quote check | Every quote found in its source, in order; malformed citations rejected; Unicode-correct | R5.01–R5.03 |
| F6 | Rule validator | Enforces the method's checkable rules: budgets, brief sections, verdict format, collisions, single-source entry | R6.01, R1.10 |
| F7 | Status and runs | Read-only status of every flow; a run folder per run | R6.02, R6.03 |
| F8 | Viewer | One offline HTML graph of one or more workspaces | R7.01, R7.02 |
| F9 | Quality and evaluation | Tests and CI from the start; one copy of the skill; spec-valid skill; published evaluation | R8.01–R8.06 |
| F10 | Project process | PRD, FSDs, traceability, feature lifecycle, issue forms, PR template, commit rules, versioning, standards, credits | R9.01–R9.13 |

## 7. Non-functional requirements

| Area | Requirement | Source |
|---|---|---|
| Runtime | Python standard library only; Python 3.11 and later (the oldest version still receiving security fixes) | R2.03, [[Python versions]](../research/citations.md#python-versions) |
| Offline | No tool makes a network request. The viewer works offline | R7.01 |
| Safety | Tools never delete or overwrite anything they didn't generate. Adopt mode copies, verifies, then removes, only after approval | R1.06, R4.03 |
| Portability | Works on Linux, macOS and Windows, including case-insensitive filesystems | R1.07 |
| Vendor neutrality | The skill names no vendor outside adapters; the entry file is `AGENTS.md`, with pointer files for tools that need another name | R1.08, R1.09 |
| Size | `SKILL.md` stays under 500 lines, per the Agent Skills specification; the entry file and briefs have budgets | R8.02, [[Agent Skills]](../research/citations.md#agent-skills) |
| License | Apache-2.0. Copyright 2026 Archiom and Raju H | R9.13 |

## 8. Success metrics

Defined, with how each is measured, in [success metrics](success-metrics.md).

## 9. Assumptions

- **A1:** The target agents can read files and follow an Agent Skill. *Check:* install test per agent at v0.1.0.
- **A2:** The personas are representative. *Check:* compare against the issues filed after v0.1.0.
- **A3:** Standard-library Python is available wherever the agent runs. The spec lists Python as a common script language [[Agent Skills]](../research/citations.md#agent-skills). *Check:* install test.
- **A4:** The effort estimates behind the [roadmap](roadmap.md) dates hold at about 15 hours a week. *Check:* actual hours are recorded at each milestone.

## 10. Risks

| Risk | Mitigation |
|---|---|
| Written guidance keeps growing: adherence falls as instructions multiply [[2]](../research/citations.md#2), and context files add cost [[5]](../research/citations.md#5) | Budgets enforced by tests; rules move into the validator |
| The evaluation shows folderflow losing on some task | Publish it anyway and change the default it contradicts |
| Docs drift from behaviour | Traceability from requirement to FSD to test to release, generated and checked in CI |
| A platform changes how it loads skills or entry files | Re-check the platform docs at each milestone |

## 11. Open questions

- **Q1:** ~~Which agent tools get a tested install path in v0.1.0?~~ **Resolved 2026-12-15:** we name agents in two tiers. *Supported* means the agent supports Agent Skills: Claude Code, Cursor, OpenCode, Google Antigravity, Hermes Agent and OpenClaw [[Agent Skills clients]](../research/citations.md#agent-skills-clients), [[Antigravity]](../research/citations.md#antigravity-skills). *Tested* means our install test passed on it (SM-13). Which agents get tested first is chosen in the specs batch (M3).
- **Q2:** Does splitting a large listing help agents at all, given the evidence against deeper routing [[7]](../research/citations.md#7)? *Resolve by:* the evaluation (M7).
- **Q3:** Who reads conduct reports sent to `support@archiom.io`? *Resolve by:* v0.1.0 (M6).

## 12. Change log

| Date | Change |
|---|---|
| 2026-12-15 | First draft |
| 2026-12-15 | Added one-line pitch, UC-09 and UC-10, "sending" as a non-goal, Q1 resolved into supported and tested agents |
| 2026-12-15 | Approved by @raju-h |
