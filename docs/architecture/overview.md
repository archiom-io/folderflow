---
status: approved
approved-by: "@raju-h"
approved-on: 2026-12-23
owner: "@raju-h"
last-reviewed: 2026-12-23
---

# How folderflow fits together

The parts, what each one does, and why the whole thing has no server, no account and no database.

## The four parts

| Part | What it is | Who made it |
|---|---|---|
| **The skill** | Text that teaches an agent the method | This project |
| **The presets** | Ready-made workspaces inside the skill | This project |
| **The tools** | Six small Python programs that check what a script can check | This project |
| **The workspace** | The person's own folder, with their files | The person and their agent |

The agent is not a part of folderflow. It's whichever one the person already uses.

```mermaid
flowchart LR
    person([Person]) -- asks, decides --> agent([Agent])
    agent -- reads --> skill[The skill and its presets]
    agent -- reads and writes --> workspace[(The workspace)]
    agent -- runs --> tools[The tools]
    tools -- check --> workspace
    person -- opens and edits --> workspace
```

In words: the person asks the agent for something. The agent reads the skill to learn how, works in the workspace, and runs the tools to check the result. The person can open every file at any time, and decides at the gates.

## What happens when

**Setting up**, once:

1. The person says what they do. The agent picks a preset, or designs a workspace.
2. It copies the preset, asks a few questions and fills the kit with the answers.
3. It runs the tools and shows what it made. From now on the workspace works without the skill.

**Working**, every time:

1. The agent reads the [entry file](../specs/formats/entry-file.md), which leads to the first stage.
2. It starts a [run](../specs/formats/run-record.md), and writes down what goes in.
3. It does one stage at a time. Each [brief](../specs/formats/brief.md) says what to read, what to do and what to write.
4. Each stage ends at a gate, which leaves a [verdict](../specs/formats/verdict.md). A fail stops the run there.

**Bringing in an old folder**, once: backup, move list, the person's yes, moves, checks. The [move list format](../specs/formats/move-list.md) has the details.

## Where things are remembered

Only in the workspace's files. The agent's own memory isn't needed: a new conversation, or another agent, can go on from the same place. That's what the cold-start test checks.

| Question | The file that answers it |
|---|---|
| What is this, and where do I start? | `AGENTS.md` |
| What does this step do? | `BRIEF.md` in the stage |
| What stays the same every time? | The kit |
| What went into this run, and did it pass? | `run.md` and the verdicts in the run folder |
| Which client is due next? | The collection's `_listing.md` |

## What an agent has to read

An agent reads only what the task at hand needs:

1. **Always:** the entry file.
2. **For this stage:** its brief, and what the brief names.
3. **For one note among many:** the listing, then the note.

Every step goes straight to the content. In the study we build on, one level of routing was enough, and a second one never helped [[7]](../research/citations.md#7). The reasons and the limits are in [ADR-0007](../decisions/0007-one-level-routing.md).

## What runs where

| What | Where | What it sends |
|---|---|---|
| The workspace | The person's computer, or wherever they keep the folder | Nothing |
| The tools | The same computer, or the app's own work space if the folder was uploaded | Nothing. They never use the network |
| The agent | The app the person chose | What it reads goes to the company behind that agent, as always |

folderflow adds no company, server or account to that. It also doesn't take away what the agent sends: see the [security model](security-model.md).

## The decisions behind it

| Decision | Record |
|---|---|
| What we build, and what we leave out | [ADR-0001](../decisions/0001-scope-and-non-goals.md) |
| The skill lives in one folder, and is never copied inside this repo | [ADR-0002](../decisions/0002-one-home-layout.md) |
| Python, with nothing to install | [ADR-0003](../decisions/0003-language-and-python-support.md) |
| How big the files an agent reads may get | [ADR-0005](../decisions/0005-size-budgets.md) |
| Which rules a tool checks, and which stay in words | [ADR-0006](../decisions/0006-enforce-in-code.md) |
| One router between the entry file and the content | [ADR-0007](../decisions/0007-one-level-routing.md) |
| Every run in a folder of its own | [ADR-0008](../decisions/0008-run-folders.md) |
| Presets, so that people who don't code can start | [ADR-0011](../decisions/0011-presets-and-audience.md) |

What each file does is on the [components](components.md) page.
