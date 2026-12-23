---
status: accepted
date: 2026-12-15
decision-makers: "@raju-h"
---

# Write the tools in Python, with nothing to install

## Context and Problem Statement

The tools have to run on many computers, started by an agent, for people who may never have installed a program for developers. Which language, and what may they depend on? This is about R2.03.

## Considered Options

- Python, with its standard library only
- Python, with packages from others
- JavaScript with Node.js
- A program compiled for each system

## Decision Outcome

Chosen option: "Python, with its standard library only", because agents commonly run it and there's nothing else to install, update or trust.

We support Python 3.11 and every later version that still gets security fixes. When a version stops getting them, our next minor release drops it.

### Consequences

- Good, because anyone can read what a tool does before running it.
- Good, because there's no package that could be taken over.
- Bad, because we write some things ourselves, such as finding links in Markdown. We test those parts against many examples.
- Bad, because Windows has no Python of its own. So the skill has to work without the tools as well (R10.05).
- We'd think again if most people turned out to have no Python and no way for their agent to run it.

## Facts used

- Which languages a skill's scripts can use depends on the agent. Python, Bash and JavaScript are named as common [[Agent Skills]](../research/citations.md#agent-skills).
- Python 3.10 reached its end of life on 2026-10-01, so 3.11 is the oldest version that still gets security fixes [[Python versions]](../research/citations.md#python-versions).
- Windows doesn't include Python [[Python on Windows]](../research/citations.md#python-windows). The one in Apple's developer tools is usually older [[Python on macOS]](../research/citations.md#python-macos).
