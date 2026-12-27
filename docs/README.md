---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-27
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

## Specs: how each part behaves

**What a file looks like**

| Format | The file |
|---|---|
| [Entry file](specs/formats/entry-file.md) | `AGENTS.md`, where every agent starts |
| [Brief](specs/formats/brief.md) | `BRIEF.md`, the instructions of one stage |
| [Verdict](specs/formats/verdict.md) | `verdict.md`, what a gate decided |
| [Run record](specs/formats/run-record.md) | `run.md`, what went into a run |
| [Notes and listings](specs/formats/listing.md) | One note per thing, and `_listing.md`, which leads to them |
| [Source notes and quotes](specs/formats/source-note.md) | Quotes that can be checked against their source |
| [Preset](specs/formats/preset.md) | A ready-made workspace |
| [Move list](specs/formats/move-list.md) | What goes where when an old folder is brought in |

**What the skill and the tools do**

| Spec | Component |
|---|---|
| [FSD-001](specs/fsd/FSD-001-skill-method.md) | The skill, the method it teaches, and the presets |
| [FSD-002](specs/fsd/FSD-002-cli-common.md) | What every tool shares |
| [FSD-003](specs/fsd/FSD-003-check-links.md) | Link checker, `check_links.py` |
| [FSD-004](specs/fsd/FSD-004-build-listing.md) | Listing generator, `build_listing.py` |
| [FSD-005](specs/fsd/FSD-005-verify-quotes.md) | Quote check, `verify_quotes.py` |
| [FSD-006](specs/fsd/FSD-006-check.md) | Rule check, `check.py` |
| [FSD-007](specs/fsd/FSD-007-status-and-runs.md) | Runs and status, `new_run.py` and `status.py` |
| [Command-line conventions](specs/cli-conventions.md) | Flags, exit codes and output, on one page |
| [Test plan for v0.1.0](specs/test-plan-v0.1.md) | What is checked before the first release, and by whom |

## Architecture: how it fits together

| Document | Answers |
|---|---|
| [Overview](architecture/overview.md) | What the parts are, and what happens when |
| [Components](architecture/components.md) | Where each part lives, and which spec it follows |
| [Security model](architecture/security-model.md) | What could go wrong for a person who uses folderflow |

## Decisions: why we chose this

| Record | Decision |
|---|---|
| [0001](decisions/0001-scope-and-non-goals.md) | Build a skill and small tools, not an app or a framework |
| [0002](decisions/0002-one-home-layout.md) | Keep the skill in exactly one folder |
| [0003](decisions/0003-language-and-python-support.md) | Write the tools in Python, with nothing to install |
| [0004](decisions/0004-license.md) | Use the Apache License 2.0 |
| [0005](decisions/0005-size-budgets.md) | Set size budgets in bytes, and keep them small |
| [0006](decisions/0006-enforce-in-code.md) | Check in code whatever a script can judge |
| [0007](decisions/0007-one-level-routing.md) | Put one router at most between the entry file and the content |
| [0008](decisions/0008-run-folders.md) | Give every run a folder of its own |
| [0009](decisions/0009-documentation-structure.md) | Keep all documents in the repository |
| [0010](decisions/0010-contribution-model.md) | Take changes through pull requests that a person answers for |
| [0011](decisions/0011-presets-and-audience.md) | Serve people who don't code, through presets |
| [0012](decisions/0012-build-releases-by-hand.md) | Build the ZIP of a release on the maintainer's computer |

## Research

| Document | Answers |
|---|---|
| [Citations](research/citations.md) | Every outside source our claims rely on |

## Taking part: how to help

| Document | Answers |
|---|---|
| [Contributing](../CONTRIBUTING.md) | Where to start, and how a change gets in |
| [Your first contribution](contributing/first-contribution.md) | How to make one small change, step by step |
| [Contributing with an AI agent](contributing/ai-agents.md) | What you answer for, and what each tool reads |
| [Feature lifecycle](contributing/feature-lifecycle.md) | How an idea becomes a release, and what a preset needs |
| [Adding a preset](contributing/adding-a-preset.md) | How to build a ready-made workspace for work that you know |
| [Issue triage](contributing/issue-triage.md) | What happens to an issue, and what the labels mean |
| [Code of conduct](../CODE_OF_CONDUCT.md) | How we treat each other, and how to report a problem |
| [Support](../SUPPORT.md) | Where to ask what |
| [Security policy](../SECURITY.md) | How to report a security problem in private |
| [Governance](../GOVERNANCE.md) | Who decides |

## Engineering: our standards

| Document | Answers |
|---|---|
| [Git workflow](engineering/git-workflow.md) | What the git words mean, how branches and commits work, and what a sign-off is |
| [Coding standard](engineering/coding-standard.md) | How we write Python, and what every tool promises |
| [Testing standard](engineering/testing-standard.md) | How we prove that something works |
| [Docs standard](engineering/docs-standard.md) | How we write, and how we back up a claim |
| [Code review](engineering/code-review.md) | What reviewers look at, and who approves |
| [Definition of done](engineering/definition-of-done.md) | When a change is finished |
| [Versioning and release](engineering/versioning-and-release.md) | What a version number means, and how a release is made |
| [Dependency policy](engineering/dependency-policy.md) | What we may rely on, and which licenses fit |
| [Security practices](engineering/security-practices.md) | How the project itself is protected |
| [AGENTS.md](../AGENTS.md) | The rules an AI agent follows in this repository |

## Templates: a head start

| Template | For |
|---|---|
| [Functional spec](templates/fsd-template.md) | How one component must behave |
| [Decision record](templates/adr-template.md) | One decision, its options and its reasons |
| [User page](templates/user-doc-template.md) | A tutorial, how-to guide, reference page or explanation |

## For users

| Page | What it's for |
|---|---|
| [Install folderflow](user/how-to/install.md) | From the ZIP to an agent that knows the skill |
| [Plan your first video](user/tutorials/getting-started.md) | A lesson from an idea to a script, without a terminal |
| [Start from a preset](user/how-to/start-from-a-preset.md) | A ready-made folder for your kind of work |
| [Bring in an old folder](user/how-to/adopt-a-folder.md) | Order in a messy folder, and the way back |
| [Presets](user/reference/presets.md) | What each one does, and what it doesn't |
| [Why it's only folders and files](user/explanation/why-folder-structure.md) | When this helps, and when it doesn't |
| [Link checker](user/reference/check-links.md) | How to start it, what each message means and what to do |
| [Listing generator](user/reference/build-listing.md) | How to make a list of your notes, and keep it up to date |
| [Quote check](user/reference/verify-quotes.md) | How to check that every quote is word for word, and what each message means |
| [Rule check](user/reference/check.md) | How to check a folder against the rules, and what each message means |
| [Start a run](user/reference/new-run.md) | A folder for one run, and a record of what goes in |
| [Run status](user/reference/status.md) | Where every run stands, and what has changed since it began |
| [Exit codes](user/reference/exit-codes.md) | The number a tool stops with |

## In the top folder

[Changelog](../CHANGELOG.md) · [License](../LICENSE) · [Notice](../NOTICE), with the credits · [Citation file](../CITATION.cff)

## Coming next

| Folder | What goes there | Milestone |
|---|---|---|
| `user/` | A page for each new tool, and more how-to guides | With each release |

## When documents disagree

1. **Glossary** wins on what a word means.
2. **Requirements** win on what must be true. The PRD summarises them.
3. **Specs** win on exact behaviour: the formats on what a file looks like, the FSDs on what the skill and the tools do.
4. **Decision records** win on why we chose something, and on the size budgets.
5. **Citations** win on what a source says.
6. **Standards** win on how we work. `CONTRIBUTING.md` and `AGENTS.md` sum them up.

If you find a conflict, open an issue. The fix goes into the document that wins, and the others link to it.

## Front matter

Every page in `docs/` starts with `status` (`draft`, `approved` or `superseded`), `owner` and `last-reviewed`. A document is `approved` only after its owner signs it off at a milestone; approved documents also carry `approved-by` and `approved-on`. Changing an approved document starts with an issue.

User pages add their `type`. Decision records have fields of their own, shown in their template. Files in the top folder have no front matter.
