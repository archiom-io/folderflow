---
status: accepted
date: 2026-12-23
decision-makers: "@raju-h"
---

# Build a skill and small tools, not an app or a framework

## Context and Problem Statement

People explain the same work to an AI agent again and again, and lose track of what it made. Folders and plain text files can hold that knowledge. What do we build so that others can work this way: an app, a framework for developers, or something smaller? The answer sets the scope of every release ([PRD](../product/prd.md)).

## Considered Options

- A skill that any agent can read, with small tools that check the result
- An app or a hosted service
- A framework in code that starts and connects agents
- A collection of folder templates, without tools

## Decision Outcome

Chosen option: "a skill with small tools", because people keep the agent they already use and there's nothing to run, pay for or sign up to.

What we leave out on purpose is listed as non-goals in the [PRD](../product/prd.md). The main ones: folderflow never sends anything, doesn't cut footage, and isn't made for many people working in the same run at once.

### Consequences

- Good, because the work stays in files that a person can open, read and change without us.
- Good, because it works with every agent that supports skills.
- Bad, because an agent may not follow the text. So everything a script can check is checked by one: [ADR-0006](0006-enforce-in-code.md).
- Bad, because folders have no locks and no queue. Two people can't safely do the same run at the same time.
- We'd think again if many people asked to share one workspace while they work.

## Facts used

- The method of using folders as a workflow has known limits: stages in sequence, a person who decides at branches, and no real-time work between agents [[1]](../research/citations.md#1).
- Agent Skills is an open format that eight of the agents we name support [[Agent Skills clients]](../research/citations.md#agent-skills-clients) [[Antigravity]](../research/citations.md#antigravity-skills).
- Assumption: people prefer to keep the agent they have. The testers of the alpha (M4) can tell us.
