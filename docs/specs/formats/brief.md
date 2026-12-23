---
status: approved
approved-by: "@raju-h"
approved-on: 2026-12-23
owner: "@raju-h"
last-reviewed: 2026-12-23
---

# Brief format: `BRIEF.md`

The short file inside a stage. It says what the stage reads, what it does, what it writes and how its output is checked.

## Where it is

A flow is a folder of stages, and each stage has one brief:

```text
flow/
├── 01-idea/BRIEF.md
├── 02-script/BRIEF.md
└── 03-clip-notes/BRIEF.md
```

- **A stage's name** is two digits, a hyphen and a word or two, in any language. The digits give the order. They can leave gaps, but no two stages share them.
- **The flow's own folder** is usually called `flow`. If a workspace has several, give each a name of its own.

## An example

This is `flow/02-script/BRIEF.md`:

```markdown
# Script

## Reads

- `01-idea/idea.md`: the idea that was approved.
- [Voice](../../kit/voice.md)

## Does

1. Write the script for the idea, in the voice of the channel.
2. Read it once more and cut whatever the idea doesn't need.

## Writes

- `02-script/script.md`: the script, ready to read aloud.

## Gate

- Checker: person
- It takes less than eight minutes to read aloud.
- Every fact in it is also in the idea.
```

## The parts

| Part | Needed | What it holds |
|---|---|---|
| `## Reads` | Yes | A list. Each line names one file or folder this stage needs, and nothing it doesn't |
| `## Does` | Yes | The steps, as a list |
| `## Writes` | Yes | A list. Each line names one file or folder this stage makes |
| `## Gate` | Yes | A list. First who checks: `Checker: person`, `Checker: script` or `Checker: model`. Then at least one line on what has to be true |
| `## Write scope` | Only if the stage writes outside its run folder | A list of links to the places it may write |

The part names and the `Checker:` line are in English, whatever language the rest is in, so that the tools can find them.

## Two kinds of path

> **Link to what stays. Name in `code` what the run brings.**

| | A link | A path in `code` |
|---|---|---|
| For | What stays the same from run to run: the kit, a collection, a listing | What belongs to one run: its inputs, and what each stage writes |
| Starts from | The brief's own folder | The [run folder](run-record.md) |
| Example | `[Voice](../../kit/voice.md)` | `01-idea/idea.md` |
| Can be opened | Now | Once that stage of a run is done |

A path in `code` always has a slash in it:

- **Under Reads**, it starts with `inputs/`, or names something that an earlier stage writes.
- **Under Writes**, it starts with the stage's own name, such as `02-script/`.
- **A folder** ends with a slash, such as `02-draft/messages/`.

So the same path appears twice: under Writes in one brief, and under Reads in a later one. That's how the tools can tell that the stages fit together.

## The gate

- **`person`:** the agent shows the output, then stops until the person says yes or no. No answer isn't a yes.
- **`script`:** the line below says which script to run and what counts as a pass.
- **`model`:** a model checks the output against the lines below. It should be a fresh look, in a new conversation or by a second agent, if the app can do that.

Whoever checks, the result goes into a [verdict](verdict.md).

## The write scope

A stage may always write to its own folder in the run. Everything else is read-only, unless the brief lists it:

```markdown
## Writes

- `01-find/found.md`: who was added, and why.
- One new note for each lead, in [clients](../../clients/).

## Write scope

- [Clients](../../clients/)
```

A write scope is never the whole workspace, the `runs/` folder or the flow itself.

## The rules

| Rule | Checked by |
|---|---|
| Every stage has a brief with all four parts, and each part has a list | [`check.py`](../fsd/FSD-006-check.md), rule `brief` |
| No two stages of a flow have the same number | Rule `brief` |
| The gate says who checks, and what has to be true | Rule `brief` |
| Everything under Writes is in the stage's own folder, or in its write scope | Rule `write-scope` |
| It fits its [budget](../../decisions/0005-size-budgets.md) | Rule `size` |
| Links lead somewhere, and each path in `code` under Reads comes from `inputs/` or an earlier stage | [`check_links.py`](../fsd/FSD-003-check-links.md) |
| The stage really wrote only where it may | A person at the gate. Files don't show who changed them |

The tools never run a script that a brief names. The agent does, after its person's app allows it.
