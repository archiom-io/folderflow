---
status: accepted
date: 2026-12-23
decision-makers: "@raju-h"
---

# Serve people who don't code, through presets

## Context and Problem Statement

The first plan was for developers and people close to them. Many others do the same work every week too, such as editing videos, finding clients or reviewing papers. Do we serve them, and how, without building a product for each field? This is about R10.01 to R10.16.

## Considered Options

- Presets: ready-made workspaces for one kind of work each, inside the one skill
- The method only: everyone describes their work, and the agent builds from there
- Developers only
- A separate skill for each field

## Decision Outcome

Chosen option: "presets inside the one skill", because a person can start with an example that fits. The method underneath stays the same for everyone.

- **Three come first**, one per layout: `video`, `client-outreach` and `research`.
- **Eighteen more are planned**, six per release. Work on the last twelve starts only after the evaluation has tested the first three.
- **Everyone else** describes their work, and the agent builds a workspace from that.
- **Some work we leave out:** scoring or ranking people, grading students, patient records, and legal, medical, tax or investment advice (R10.07).

### Consequences

- Good, because nobody has to understand stages and gates before the first result.
- Good, because the first three also serve as worked examples.
- Bad, because each preset needs published sources, a reviewer and someone from the field to try it.
- Bad, because the skill has to work without a terminal and without Python (R10.05, R10.09).
- We'd think again if the evaluation showed that presets don't help.

## Facts used

- In one benchmark, skills written by people raised scores by 24.1 points in media and content production, from only 5 tasks, by 28.8 in natural science and by 11.6 in software engineering. Skills that models wrote for themselves scored below having none [[8]](../research/citations.md#8).
- After computing, the most common tasks in people's work conversations with Claude are office work (12%), arts and media (10%) and education (8%) [[Economic Index]](../research/citations.md#economic-index).
- EU law lists AI that filters job applications, or evaluates candidates or learning outcomes, as high-risk [[EU AI Act]](../research/citations.md#eu-ai-act).
- We have no data on which field wants a preset most.
