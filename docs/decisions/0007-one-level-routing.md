---
status: accepted
date: 2026-12-23
decision-makers: "@raju-h"
---

# Put one router at most between the entry file and the content

## Context and Problem Statement

An agent can't read a whole workspace, so files lead it to the right place. How many such steps may there be? This is about R1.02, and about what "one level deep" means in practice.

## Considered Options

- Everything linked from the entry file
- One router in between, if a collection needs it
- As many levels as there are folders

## Decision Outcome

Chosen option: "one router in between", because the entry file has to stay small, and a second router brings no gain in the study we rely on.

```text
AGENTS.md  →  the content                      a brief, a file in the kit
AGENTS.md  →  _listing.md  →  the content      a note in a collection
AGENTS.md  →  a router  →  another router      never
```

The entry file is the top router. "One level" counts the routers below it. So the entry file may lead to a listing, and a listing never leads to another listing. The `depth` rule in [`check.py`](../specs/fsd/FSD-006-check.md) checks this.

### Consequences

- Good, because an agent is two steps away from anything at most.
- Good, because there's no folder overview to keep up to date by hand.
- Bad, because the listing of a very large collection gets long. Above its [budget](0005-size-budgets.md) the tool warns, and whether splitting helps is an open question (Q2 in the [PRD](../product/prd.md#11-open-questions)).
- We'd think again if the evaluation (M7) showed that a second level helps in large workspaces.

## Facts used

- One level of routing, from a description to a table to the content, did best in the study we rely on. A second level didn't help, and sometimes made the answers worse [[7]](../research/citations.md#7).
- The same study found that routing pays off only once there's a lot of material [[7]](../research/citations.md#7). So a small workspace links straight to its files.
