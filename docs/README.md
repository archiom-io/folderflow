---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-23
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

## Taking part: how to help

| Document | Answers |
|---|---|
| [Contributing](../CONTRIBUTING.md) | Where to start, and how a change gets in |
| [Your first contribution](contributing/first-contribution.md) | How to make one small change, step by step |
| [Contributing with an AI agent](contributing/ai-agents.md) | What you answer for, and what each tool reads |
| [Feature lifecycle](contributing/feature-lifecycle.md) | How an idea becomes a release, and what a preset needs |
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

## In the top folder

[Changelog](../CHANGELOG.md) · [License](../LICENSE) · [Notice](../NOTICE), with the credits · [Citation file](../CITATION.cff)

## Coming next

| Folder | What goes there | Milestone |
|---|---|---|
| `specs/`, `architecture/`, `decisions/` | Functional specs (FSDs), file formats, architecture, decision records | M3 |
| `user/` | Tutorials, how-to guides, reference and explanations | M4 onward |

## When documents disagree

1. **Glossary** wins on what a word means.
2. **Requirements** win on what must be true. The PRD summarises them.
3. **Specs (FSDs)** win on exact behaviour, once written.
4. **Citations** win on what a source says.
5. **Standards** win on how we work. `CONTRIBUTING.md` and `AGENTS.md` sum them up.

If you find a conflict, open an issue. The fix goes into the document that wins, and the others link to it.

## Front matter

Every page in `docs/` starts with `status` (`draft`, `approved` or `superseded`), `owner` and `last-reviewed`. A document is `approved` only after its owner signs it off at a milestone; approved documents also carry `approved-by` and `approved-on`. Changing an approved document starts with an issue.

User pages add their `type`. Decision records have fields of their own, shown in their template. Files in the top folder have no front matter.
