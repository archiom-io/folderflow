---
status: accepted
date: 2026-12-23
decision-makers: "@raju-h"
---

# Take changes through pull requests that a person answers for

## Context and Problem Statement

Anyone may offer a change, and many will be written with an AI agent. How does a change get in, and who answers for it? This is about R9.04 to R9.07, R9.14 and R9.15.

## Considered Options

For how a change gets in:

- Pull requests into a protected `main`, each merged as one commit
- Direct commits by trusted people

For the promise that a contributor may share the work:

- A sign-off on every commit, the Developer Certificate of Origin (DCO)
- A signed agreement with each contributor
- Nothing

For AI agents:

- Welcome, as long as a person reads, signs off and answers for the change
- Not allowed
- Allowed without a word about it

## Decision Outcome

Chosen options: "pull requests into a protected `main`", "a sign-off" and "welcome, as long as a person answers for it". Together they ask little of a contributor, and there's always a person to talk to.

The rules are in the [git workflow](../engineering/git-workflow.md) and in [contributing with an AI agent](../contributing/ai-agents.md). Agents get theirs from one file, [`AGENTS.md`](../../AGENTS.md).

### Consequences

- Good, because every change on `main` has a title, a reason and a name.
- Good, because an agent never signs, sends or merges anything by itself.
- Bad, because people who are new to git have to learn what a sign-off is.
- Bad, because the lead maintainer's own changes have no second reviewer until there's another maintainer.
- We'd think again about the sign-off if it kept people from contributing.

## Facts used

- What a sign-off certifies is written in the DCO [[DCO]](../research/citations.md#dco).
- The Linux kernel lets no agent add a sign-off, and holds the person who submits fully responsible [[Linux kernel]](../research/citations.md#linux-ai). LLVM asks for a person in the loop, and for the use of AI to be named [[LLVM]](../research/citations.md#llvm-ai).
- Commit titles and branch names follow published conventions [[Conventional Commits]](../research/citations.md#conventional-commits) [[Conventional Branch]](../research/citations.md#conventional-branch).
- GitHub can enforce the rules on `main` in every public repository [[GitHub rulesets]](../research/citations.md#github-rulesets).
