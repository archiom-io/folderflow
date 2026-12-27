---
status: accepted
date: 2026-12-27
decision-makers: "@raju-h"
---

# Build the ZIP of a release on the maintainer's computer

## Context and Problem Statement

Every release needs one ZIP to upload in an agent app (R10.06). [ADR-0002](0002-one-home-layout.md) says that a workflow builds it. That was a plan, because no workflow like that existed. Who builds the ZIP? Issue [#22](https://github.com/archiom-io/folderflow/issues/22) asks for this decision.

## Considered Options

- A script that the maintainer runs
- A GitHub workflow that a new tag starts

## Decision Outcome

Chosen option: "a script that the maintainer runs", because we can try the ZIP before anything is public, and no workflow needs the right to change this repository.

`tools/build_zip.py` takes the files from a commit, not from the folder, so nothing unsaved gets in. The maintainer adds the ZIP to a draft release and then publishes it as an immutable one.

This replaces one half-sentence of ADR-0002, "and a workflow builds that". The rest of that record stands.

### Consequences

- Good, because there's one workflow less to look after and to protect.
- Good, because the same commit gives the same ZIP on the same computer. Anyone can build it and compare what's inside.
- Bad, because people have to trust the maintainer's computer.
- Bad, because a person can forget a step. The [release checklist](../engineering/versioning-and-release.md#release-checklist) names them all.
- We'd think again if somebody else also made releases, or if we made them often.

## Facts used

- The files and the tag of an immutable release can't be changed afterwards, and GitHub makes a record of them that anyone can verify [[Immutable releases]](../research/citations.md#immutable-releases).
- An uploaded ZIP needs the skill folder at its root [[Claude skill ZIP]](../research/citations.md#claude-skill-zip).
