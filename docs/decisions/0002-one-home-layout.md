---
status: accepted
date: 2026-12-23
decision-makers: "@raju-h"
---

# Keep the skill in exactly one folder

## Context and Problem Statement

Each agent looks for skills in a folder of its own. It's tempting to keep a copy for each one in this repository. Where does the skill live, so that there's only one version of it? This is about R8.03.

## Considered Options

- One folder, `skills/folderflow/`, and nothing else
- The skill at the top of the repository
- A copy for each agent, kept the same by a script

## Decision Outcome

Chosen option: "one folder, `skills/folderflow/`", because a second copy is a second version sooner or later.

Lists that some agents need to find a skill may point to that folder, and never copy it. A test fails if a second `SKILL.md` with this name turns up. The only copy we make is the ZIP of a release, and a workflow builds that.

### Consequences

- Good, because a fix is made once and reaches everyone.
- Good, because people can download that one folder without our tests and documents.
- Bad, because contributors have to install the skill to try it. Opening this repository isn't enough.
- We'd think again if an important agent couldn't use a skill that isn't in its own folder.

## Facts used

- A skill's `name` has to match its folder [[Agent Skills]](../research/citations.md#agent-skills).
- An uploaded ZIP needs the skill folder at its root [[Claude skill ZIP]](../research/citations.md#claude-skill-zip).
- Google Antigravity loads skills from `.agents/skills/` in a workspace, or from a folder for all of them [[Antigravity]](../research/citations.md#antigravity-skills). Others use other places.
