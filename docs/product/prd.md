---
status: approved
approved-by: "@raju-h"
approved-on: 2026-12-23
owner: "@raju-h"
last-reviewed: 2026-12-23
---

# Product requirements document (PRD)

| | |
|---|---|
| Product | folderflow |
| Status | Approved by the owner on 2026-12-23. Changes go through an issue |
| Owner | Raju H ([@raju-h](https://github.com/raju-h)) for [Archiom](https://archiom.io) |
| Covers | v0.1.0 to v0.4.0, with later items listed |

Terms are defined in the [glossary](glossary.md). Requirement IDs (R-IDs) point to [requirements](../requirements/requirements.md). Sources are in [citations](../research/citations.md).

## 1. Problem

**One line:** stop re-explaining your work to AI; write it down once as folders, and any agent that supports Agent Skills can run it, step by step, while you stay in charge.

People who repeat multi-step work with an AI agent have two common options. One long prompt is opaque and fragile. Orchestration code needs a developer and hides the intermediate work. Neither lets the owner of the process see its state, correct a step and rerun it without code. The [vision](vision.md) has the full statement.

**It isn't only a developer's problem.** After computing, the most common tasks in people's work conversations with Claude are office and administrative work, arts and media, and education [[Economic Index]](../research/citations.md#economic-index). We assume most people doing that work would rather start from something ready-made than design a workspace from scratch (A5).

## 2. Goals and non-goals

**Goals:**
- **G1:** Turn a described process or an existing folder into a workspace that an agent with no memory can operate from the files alone (the cold-start test).
- **G2:** Make every step's output a plain file a person can inspect and edit, with a gate before the next step.
- **G3:** Check every mechanically checkable rule with a tool. Fail closed.
- **G4:** Work with any agent that reads Agent Skills. The tools need only standard Python, and the skill still works where Python isn't installed.
- **G5:** Measure folderflow against a single long prompt and publish the results, losses included.
- **G6:** Serve people who don't write code: a ready-made preset for their kind of work, and set-up without a terminal, git or Python.

**Non-goals:**
- **Running at scale:** real-time multi-agent loops, multi-user serving, a runtime, server or database, automatic branching.
- **Acting for you:** sending or publishing anything on the user's behalf (email, messages, posts, payments), or collecting leads by scraping.
- **Editing media:** cutting footage, editing photos, mixing audio. Presets plan, organise and write around the media.
- **Judging people:** scoring or filtering applicants, screening tenants or buyers, grading students, deciding who qualifies for something. The EU lists several of these as high-risk uses of AI [[EU AI Act]](../research/citations.md#eu-ai-act).
- **Regulated advice and records:** legal, medical, tax or investment advice; patient records.
- **Vendor-specific features in the core.**

See [vision § What folderflow is not](vision.md#what-folderflow-is-not).

## 3. Users

Five personas: P1 Maya (repeat-process owner), P2 Dev (repo maintainer), P3 Ana (source-driven researcher), P4 Sam (contributor) and P5 Kai (video creator). Maya, Ana and Kai are never asked to use a terminal, git or Python. See [personas](personas.md).

## 4. Use cases

UC-01 to UC-14 in [use cases](use-cases.md). v0.1.0 fully supports all of them except UC-07 (growing a collection past its budget). That one arrives in v0.2.0 with R4.02, once splitting has been measured.

## 5. Scope per release

| Release | Contains | Requirement set |
|---|---|---|
| **v0.1.0** | The skill (new mode and adopt mode, three layouts); the first three presets; a ZIP to upload; link checker; listing generator; quote check; rule validator; status; run folders; full project and contribution docs | every **M** (must) requirement, plus the **S** ones built before release: R1.04, R2.07, R3.03, R6.03, R9.07, R9.10, R9.12, R9.13, R10.10, R10.11 (63 in all) |
| **v0.2.0** | Six more presets; offline workspace viewer; published evaluation; measured listing split | the remaining **S** requirements: R4.02, R7.01, R7.02, R8.06, R10.12 |
| **v0.3.0** | Six more presets, for creative work and planning | R10.14 |
| **v0.4.0** | Six more presets, for numbers and private papers; number check | R5.04, R10.15, R10.16 |
| **Later** | Hook adapter for agent tools; other candidates from [roadmap § Later](roadmap.md#later) | R6.04, plus new ones through the feature process |

Version numbers follow Semantic Versioning. While the version is 0.y.z the public interface may still change [[SemVer]](../research/citations.md#semver).

### Presets

A preset is a ready-made workspace for one kind of work. The agent copies it, asks a few questions and fits it to the person. Someone whose work isn't listed can still have a workspace built from scratch (UC-01).

| Release | Preset | For | It sets up | How the field already works |
|---|---|---|---|---|
| v0.1.0 | `video` | Video editors, YouTubers | Idea → script → clip notes → edit plan → publish | Five production stages [[Vimeo]](../research/citations.md#vimeo); folder templates [[Post Haste]](../research/citations.md#post-haste) |
| v0.1.0 | `client-outreach` | Freelancers, small agencies | One note per lead, and drafts to approve | Leads tracked through stages [[HubSpot]](../research/citations.md#hubspot) |
| v0.1.0 | `research` | Researchers, students | Sources, findings and checked quotes | A standard folder layout [[TIER]](../research/citations.md#tier); reviews run in phases [[PRISMA]](../research/citations.md#prisma) |
| v0.2.0 | `podcast` | Podcasters | An episode from plan to show notes | Production stages [[UW podcasting]](../research/citations.md#uw-podcasting) |
| v0.2.0 | `writing` | Journalists, bloggers, newsletter writers | Interview notes, a fact list, drafts | Quotes are never altered [[AP]](../research/citations.md#ap) |
| v0.2.0 | `teaching` | Teachers, trainers, course makers | Goals, lesson plans, materials | Five design phases [[ADDIE]](../research/citations.md#addie) |
| v0.2.0 | `translation` | Translators, localisers | Term list, draft, revision, final check | Translate, revise, verify [[ISO 17100]](../research/citations.md#iso-17100) |
| v0.2.0 | `family-history` | Genealogists, families | One note per source and person, with proof | Complete, accurate citations [[Genealogical Proof Standard]](../research/citations.md#genealogical-proof) |
| v0.2.0 | `job-search` | Job seekers | One note per application, and tailored drafts | A weekly log of contacts [[Job-search log]](../research/citations.md#job-search-log) |
| v0.3.0 | `photography` | Photographers | One run per shoot: shot list, selection, edit notes, captions, delivery | From import and review to export [[darktable]](../research/citations.md#darktable) |
| v0.3.0 | `music` | Music producers, home studios | One run per song: session plan, take notes, mix notes, credits, delivery list | A sample folder layout and a metadata checklist [[Recording Academy]](../research/citations.md#recording-academy) |
| v0.3.0 | `design` | Designers, agencies | One run per project: research, the problem to solve, ideas, delivery | Four phases [[Double Diamond]](../research/citations.md#double-diamond) |
| v0.3.0 | `marketing` | Marketers, small shops | One run per campaign: goals, audience, ideas, plan, results | Five planning steps [[OASIS]](../research/citations.md#oasis) |
| v0.3.0 | `events` | Event planners, clubs, schools | One run per event: purpose, tasks, permissions, safety, budget, publicity, wrap-up | Eight planning steps [[GOV.UK events]](../research/citations.md#govuk-events) |
| v0.3.0 | `grants` | Grant writers, nonprofits, researchers | One note per fund with its deadline and rules, and drafts to approve | Three phases, from pre-award to post-award [[Grants.gov]](../research/citations.md#grants-gov) |
| v0.4.0 | `data-analysis` | Data analysts | Question, method, analysis and write-up, with a log of assumptions and decisions | Four stages [[AQuA Book]](../research/citations.md#aqua-book) |
| v0.4.0 | `records` | Small businesses, sole traders | One note per receipt or invoice, and a monthly check for what's missing | Sorted by year, and by type of income or expense [[IRS records]](../research/citations.md#irs-records) |
| v0.4.0 | `support-answers` | Customer-support teams | One note per question, with an answer the team can reuse | Capture, structure, reuse, improve [[KCS]](../research/citations.md#kcs) |
| v0.4.0 | `real-estate` | Real-estate agents | One note per sale, with the papers it still needs and the next date | A checklist of documents for each sale, in Colorado [[Colorado rule 6.20]](../research/citations.md#colorado-files) |
| v0.4.0 | `document-review` | Lawyers, legal teams | One note per document, with exact quotes and page numbers | Review as one of several stages [[EDRM]](../research/citations.md#edrm) |
| v0.4.0 | `household` | Households, carers | One note per document: what it is, where it is, when to look at it again | Four groups of papers, with a review date for each [[FEMA kit]](../research/citations.md#fema-kit) |

The v0.1.0 presets cover one layout each, so they also serve as the project's worked examples.

**Proof first.** Work on the v0.3.0 and v0.4.0 presets starts only after the evaluation (M7) has tested the first three. If those don't help people, we fix them before adding more.

**The order can change.** We have no data yet on which group wants a preset most. What people ask for, and who offers to test, can move a preset up (Q5). The last six come last because mistakes with numbers, legal papers or private documents cost more.

**Some presets have limits of their own**, on top of the [non-goals](#2-goals-and-non-goals):

- `marketing` never writes a fake review or testimonial. A US federal rule bans them [[Fake reviews rule]](../research/citations.md#fake-reviews).
- `grants` checks the funder's rule on AI first. The US National Institutes of Health, for example, doesn't consider applications substantially developed by AI to be the applicant's original ideas [[NIH on AI]](../research/citations.md#nih-ai).
- `records` gives no tax advice, and a person checks the totals.
- `support-answers` leaves customers' names out.
- `real-estate` never screens buyers or tenants. It checks adverts against the fair-housing rule [[Fair-housing adverts]](../research/citations.md#fair-housing).
- `document-review` is for legal professionals only. It finds and quotes, it never advises, and a lawyer checks everything. Before any client information goes in, it asks whether the client has agreed. The American Bar Association says that a self-learning AI tool needs the client's informed consent first [[ABA opinion on AI]](../research/citations.md#aba-ai).
- `household` never stores account numbers, ID numbers or passwords (R10.16).

## 6. Functional overview

Each capability lists the requirements that define it. Behaviour is specified in detail in the FSDs, written in the specs batch.

| # | Capability | What it does | R-IDs |
|---|---|---|---|
| F1 | Workspace method | Teaches the agent to design or adopt a workspace: entry file, stages, briefs, gates, kit, layouts, one-level routing, single source, links that still lead to the same item | R1.01–R1.09, R1.11 |
| F2 | Shared tool behaviour | Every tool validates its arguments, fails closed, stays inside the workspace folder, skips git-ignored files, handles any language, and offers JSON output | R2.01–R2.08 |
| F3 | Link checker | Every link and brief input path resolves; headings checked; code fences ignored; link graph on request | R3.01–R3.03 |
| F4 | Listing generator | Generates listings, shows and sorts by chosen fields such as a next date, reports drift and over-budget listings, removes only its own stale files | R4.01–R4.04 |
| F5 | Quote check | Every quote found in its source, in order; malformed citations rejected; Unicode-correct | R5.01–R5.03 |
| F6 | Rule validator | Enforces the method's checkable rules: budgets, brief sections, verdict format, collisions, single-source entry, move lists | R6.01, R1.10 |
| F7 | Status and runs | Read-only status of every flow; a run folder per run; size and date instead of a hash for very large files | R6.02, R6.03, R10.10 |
| F8 | Viewer | One offline HTML graph of one or more workspaces | R7.01, R7.02 |
| F9 | Quality and evaluation | Tests and CI from the start; one copy of the skill; spec-valid skill; published evaluation | R8.01–R8.06 |
| F10 | Project process | PRD, FSDs, traceability, feature lifecycle, issue forms, PR template, commit rules, versioning, standards, credits, rules for AI agents, a protected `main` | R9.01–R9.15, R10.11 |
| F11 | Presets | Ready-made workspaces, loaded only when chosen, each with its sources, its reviewer, the outside rules to check first and clear limits | R10.01–R10.03, R10.07, R10.08, R10.12–R10.16 |
| F12 | Safe and simple for everyone | Protected files never move; the skill works without Python, a terminal or git; one ZIP to upload | R10.04–R10.06, R10.09 |
| F13 | Number check | Confirms that a number taken from a table is in the cell its note points to | R5.04 |

## 7. Non-functional requirements

| Area | Requirement | Source |
|---|---|---|
| Runtime | The tools use the Python standard library only, on Python 3.11 and later (the oldest version still receiving security fixes). Without Python the skill still works, and says which checks were not run | R2.03, R10.05, [[Python versions]](../research/citations.md#python-versions) |
| Set-up | No terminal, git or code. Each release has one ZIP to upload | R10.06, R10.09, [[Claude skill ZIP]](../research/citations.md#claude-skill-zip) |
| Offline | No tool makes a network request. The viewer works offline | R7.01 |
| Safety | Tools never delete or overwrite anything they didn't generate, and never leave the workspace folder. Adopt mode copies, verifies, then removes, only after approval. It never moves protected files | R1.06, R2.08, R4.03, R10.04 |
| Privacy | A preset that holds other people's personal data says so, and says how to keep it out of public places. One for private papers never stores account numbers, ID numbers or passwords | R10.08, R10.16 |
| Portability | Works on Linux, macOS and Windows, including case-insensitive filesystems | R1.07 |
| Vendor neutrality | The skill names no agent vendor outside adapters; the entry file is `AGENTS.md`, with pointer files for tools that need another name | R1.08, R1.09 |
| Size | `SKILL.md` stays under 500 lines, per the Agent Skills specification; the entry file, briefs and presets have budgets | R8.02, R10.02, [[Agent Skills]](../research/citations.md#agent-skills) |
| License | Apache-2.0. Copyright 2026 Archiom and Raju H | R9.13 |

## 8. Success metrics

Defined, with how each is measured, in [success metrics](success-metrics.md).

## 9. Assumptions

- **A1:** The target agents can read files and follow an Agent Skill. *Check:* install test per agent at v0.1.0.
- **A2:** The personas are representative. *Check:* compare against the issues filed after v0.1.0.
- **A3:** ~~Standard-library Python is available wherever the agent runs.~~ **Withdrawn 2026-12-23: it's wrong for many people.** Windows doesn't include Python [[Python on Windows]](../research/citations.md#python-windows), and the copy on a Mac is usually older and incomplete [[Python on macOS]](../research/citations.md#python-macos). The skill has to work without it (R10.05).
- **A4:** The [roadmap](roadmap.md) dates assume the owner reviews one batch a week and each passes the first time. *Check:* review dates are recorded at each milestone.
- **A5:** A ready-made preset helps people more than starting from nothing. The evidence so far is about skills in general, not folder presets. In one benchmark, curated skills raised scores by 28.8 points in natural science and 24.1 in media, against 11.6 in software engineering, but only 5 of the 87 tasks were media tasks [[8]](../research/citations.md#8). *Check:* the evaluation (M7).
- **A6:** Video, client outreach and research are the right first three. The owner chose them, and they cover one layout each. *Check:* preset requests after v0.1.0 (SM-17).
- **A7:** The three layouts and our file formats can carry all 21 presets. So far we have only checked this on paper, on 2026-12-23. *Check:* the cold-start test of each preset (R10.01, R10.12, R10.14, R10.15).

## 10. Risks

| Risk | Mitigation |
|---|---|
| Written guidance keeps growing: adherence falls as instructions multiply [[2]](../research/citations.md#2), and context files add cost [[5]](../research/citations.md#5) | Budgets enforced by tests; rules move into the validator |
| The evaluation shows folderflow losing on some task | Publish it anyway and change the default it contradicts |
| Docs drift from behaviour | Traceability from requirement to FSD to test to release, generated and checked in CI |
| A platform changes how it loads skills or entry files | Re-check the platform docs at each milestone |
| A preset is shallow or wrong for its field. Skills that models wrote for themselves scored below having none [[8]](../research/citations.md#8) | A named person reviews every preset. Someone from the field tries it, or it says nobody has (R10.03) |
| Tidying a folder breaks a video, photo or design project, because its app expects files to stay where they are [[OpenShot]](../research/citations.md#openshot), [[darktable]](../research/citations.md#darktable), [[Inkscape]](../research/citations.md#inkscape) | Protected files never move (R10.04) |
| Presets make the skill heavy | One line each in `SKILL.md`, and only the chosen one is loaded (R10.02) |
| Agents stop picking the skill, because its description has 1,024 characters for 21 kinds of work [[Agent Skills]](../research/citations.md#agent-skills) | Describe the job, not the list. The cold-start test shows whether an agent still picks it |
| Twelve more presets pull attention away from the first three | Until v0.2.0 is out, only the changes that every preset needs get any work: R4.04, R10.04 and R10.13 |
| A preset for numbers, legal papers or private papers gets something wrong, and it costs someone money | These six come last. A tool checks the numbers (R5.04), and professionals review `document-review` and `records` (R10.15) |
| An app opens the folder but doesn't read the entry file. The help pages for Claude Cowork and ChatGPT don't say they read `AGENTS.md` [[Claude Cowork]](../research/citations.md#cowork), [[ChatGPT folders]](../research/citations.md#chatgpt-folders) | Set-up ends with the exact sentence to say next time (R10.09); each app gets an install test before we call it tested |
| Other tools already cover sales outreach, and seven of the twelve later kinds of work [[Role plugins]](../research/citations.md#role-plugins) | Lead with what's different: plain files the person owns, any agent, no accounts to connect |

## 11. Open questions

- **Q1:** ~~Which agent tools get a tested install path in v0.1.0?~~ **Resolved 2026-12-15:** we name agents in two tiers. *Supported* means the agent supports Agent Skills: Claude Code, Grok Build (formerly Cursor), OpenCode, Google Antigravity, Hermes Agent and OpenClaw [[Agent Skills clients]](../research/citations.md#agent-skills-clients), [[Antigravity]](../research/citations.md#antigravity-skills). *Tested* means our install test passed on it (SM-13). Which agents get tested first is chosen in the specs batch (M3). *Added 2026-12-23:* Claude, and ChatGPT & Codex, are on the same list. They matter most to people who don't use a terminal, so both get an install test.
- **Q2:** Does splitting a large listing help agents at all, given the evidence against deeper routing [[7]](../research/citations.md#7)? *Resolve by:* the evaluation (M7).
- **Q3:** Who reads conduct reports sent to `support@archiom.io`? *Resolve by:* v0.1.0 (M6).
- **Q4:** Who from each field tries the first three presets: a video creator, a freelancer and a researcher? *Resolve by:* the alpha (M4). Without them, a preset ships marked as untried.
- **Q5:** ~~Which presets come after the first nine?~~ **Resolved 2026-12-23:** twelve more, in two sets ([issue #3](https://github.com/archiom-io/folderflow/issues/3)). In what order is still open. *Resolve by:* the start of work on v0.3.0, from requests through the preset form (SM-17) and offers to test.
- **Q6:** Who reviews the two presets that need a professional: a lawyer for `document-review`, and a bookkeeper or accountant for `records`? *Resolve by:* the start of work on v0.4.0. Without them, those two don't ship.

## 12. Change log

| Date | Change |
|---|---|
| 2026-12-15 | First draft |
| 2026-12-15 | Added one-line pitch, UC-09 and UC-10, "sending" as a non-goal, Q1 resolved into supported and tested agents |
| 2026-12-15 | Approved by @raju-h |
| 2026-12-23 | Widened beyond developers ([issue #1](https://github.com/archiom-io/folderflow/issues/1)): presets, goal G6, persona P5, UC-11 to UC-14, 14 new requirements (R1.11, R2.08, R10.01–R10.12). A3 withdrawn, A4 replaced, A5 and A6 added |
| 2026-12-23 | Approved by @raju-h |
| 2026-12-23 | Rules for contributing with AI agents, and a protected `main` ([issue #2](https://github.com/archiom-io/folderflow/issues/2)): R9.14 and R9.15 added. Cursor is now called Grok Build |
| 2026-12-23 | Approved by @raju-h |
| 2026-12-23 | Twelve more presets planned, in v0.3.0 and v0.4.0 ([issue #3](https://github.com/archiom-io/folderflow/issues/3)): six new requirements (R4.04, R5.04, R10.13–R10.16), R10.04 extended, A7 and Q6 added, Q5 resolved except for the order |
| 2026-12-23 | Approved by @raju-h |
