---
status: approved
approved-by: "@raju-h"
approved-on: 2026-12-23
owner: "@raju-h"
last-reviewed: 2026-12-23
---

# Feature lifecycle

How an idea becomes part of folderflow, and who does what. Every new feature and every preset takes this path (R9.04).

**It's a feature if users will see it or rely on it:** a new tool, flag, file format or preset, or a different result from an old one. Fixing a bug or a page is shorter: an issue if there's something to discuss, then a pull request.

| Step | Who | Ends with |
|---|---|---|
| 1. Idea | Anyone | An issue |
| 2. Triage | A maintainer | Accepted, a question back, or a "no" with the reason |
| 3. Requirement | A maintainer, often with you | A new or changed ID in the requirements |
| 4. Spec | Whoever builds it | An approved description of how it behaves |
| 5. Decision | Whoever builds it | A decision record, if there was a real choice to make |
| 6. Build | You | A pull request, with tests and docs |
| 7. Review | A maintainer | An approval |
| 8. Release | A maintainer | Your change in a version, and in the changelog |

**Why agree on so much first?** Because without it, three people fix the same thing in three different ways, and two of them worked for nothing. Changing a sentence in a spec costs less than changing finished code.

## Step by step

### 1. Idea

[Open an issue](https://github.com/archiom-io/folderflow/issues/new/choose) with the feature form, or the preset form for a kind of work. Describe the problem before the solution. You don't have to be able to build it.

### 2. Triage

A maintainer looks at new issues about once a week. If the answer is no, they say why. [How issues are sorted](issue-triage.md).

### 3. Requirement

An accepted idea gets one line in [requirements](../requirements/requirements.md): what must be true, how important it is, which release it's for, and how we'll check it. If you can't say how to check it, it isn't ready.

### 4. Spec

The functional spec (FSD) says exactly how the feature behaves, in numbered statements that can each be tested. That includes what happens when things go wrong. A new tool gets its own, from the [FSD template](../templates/fsd-template.md). A smaller change adds to an existing one.

**The lead maintainer approves the spec before anyone writes code** (R9.02).

### 5. Decision

Was there more than one good way, and would changing your mind later be expensive? Then write a decision record, from the [ADR template](../templates/adr-template.md). Most features don't need one.

### 6. Build

One [branch](../engineering/git-workflow.md#branch-rules), one pull request, with tests and docs in it. Name the requirement and the spec section in the form. You're finished when the [definition of done](../engineering/definition-of-done.md) is met.

### 7. Review

One maintainer reviews it. [What they look for](../engineering/code-review.md), and in which order.

### 8. Release

Your line in the changelog moves from `[Unreleased]` into the next version. [How releases work](../engineering/versioning-and-release.md).

## Presets

A preset takes the same path, but its "code" is a ready-made workspace. You don't have to be a developer: knowing the work matters more. A step-by-step guide follows with the first presets (M4).

A preset is accepted when all of this is true (R10.11).

**The kind of work**

- [ ] People repeat it, in steps, with files.
- [ ] It fits one of the three layouts: flow, registry or sourcebook.
- [ ] At least one published source describes how the field does it, and the preset links to it (R10.03).
- [ ] It stays inside [the limits](../product/prd.md#2-goals-and-non-goals). It doesn't score, rank or filter people, grade students, handle patient records, or give legal, medical, tax or investment advice. It sends nothing, and collects no leads by scraping (R10.07).

**The files**

- [ ] Its entry file says who it's for, what the agent asks first, where the steps come from and who reviewed it (R10.03).
- [ ] It lists the outside rules to check before work starts, with a link to each, or says there are none (R10.13).
- [ ] It names any files of its own that must stay put, such as receipts or contracts (R10.04).
- [ ] If it holds other people's personal data, the entry file says so, and says how to keep it private (R10.08).
- [ ] If it's for private papers, it never stores account numbers, ID numbers or passwords (R10.16).
- [ ] Every stage has a brief with its four parts, and ends at a gate (R1.03, R1.05).
- [ ] It fits the size budget (R10.02), and names no particular AI agent (R1.09).

**The trial**

- [ ] An agent with no memory of it can set it up and run it: the cold-start test.
- [ ] It works without Python, a terminal or git (R10.05, R10.09).
- [ ] Protected files stay where they are (R10.04).
- [ ] A named person has reviewed it.
- [ ] Someone who does this work has tried it, or the preset says that nobody has yet.
