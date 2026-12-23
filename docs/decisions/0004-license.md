---
status: accepted
date: 2026-12-15
decision-makers: "@raju-h"
---

# Use the Apache License 2.0

## Context and Problem Statement

Without a license, nobody may reuse folderflow. Which one lets people use it freely, at work too, and keeps the credits? This is about R9.13.

## Considered Options

- Apache License 2.0
- MIT License
- A license that asks for changes to be shared, such as the GPL

## Decision Outcome

Chosen option: "Apache License 2.0", because it lets anyone use and change the project, includes a patent license, and has a place for credits that travels with every copy.

The copyright holders are Archiom and Raju H. The credits are in [`NOTICE`](../../NOTICE).

### Consequences

- Good, because companies can use folderflow without asking.
- Good, because whoever passes it on has to pass the credits on too.
- Bad, because the text is long, and changed files have to say that they were changed.
- Bad, because code under some other licenses can't be added. The [dependency policy](../engineering/dependency-policy.md) says which.
- We'd think again only if both copyright holders agreed to it.

## Facts used

- Apache-2.0 grants a patent license in section 3, and asks in section 4 that the text of `NOTICE` is passed on: see our [`LICENSE`](../../LICENSE).
- The text of the MIT License doesn't mention patents [[MIT License]](../research/citations.md#mit-license).
- Which licenses fit into an Apache-2.0 project is listed by the Apache Software Foundation [[ASF licenses]](../research/citations.md#asf-licenses).
