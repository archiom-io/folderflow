---
status: approved
approved-by: "@raju-h"
approved-on: 2026-12-23
owner: "@raju-h"
last-reviewed: 2026-12-23
---

# Entry file format: `AGENTS.md`

The first file an agent reads in a workspace. It says what the workspace is for and where to go for each kind of task, and nothing more.

## An example

```markdown
# Studio channel

Plans and writes videos for a small pottery channel. It never cuts footage.

## Where to go

| To do this | Go to |
|---|---|
| Make the next video | [The first stage](flow/01-idea/BRIEF.md) |
| Look up the voice or the title rules | [Kit](kit/) |
| See earlier videos | [Runs](runs/) |

## Always

- Wait for a yes at every gate that says `Checker: person`.

## Protected files

- `media/`: footage and the editing project.

## Next time

"Let's make the next video."
```

## What goes in it

| Part | Needed | What it says |
|---|---|---|
| Title and a sentence or two | Always | What this workspace is for, and what it doesn't do |
| `## Where to go` | Always | One line per kind of task, with a link to where that work starts |
| `## Always` | If there are any | The few rules that hold for every task, such as waiting at a gate |
| `## Protected files` | If there are any | Files that must never move, each as a path or a kind in `code`: see [protected files](move-list.md#protected-files) |
| `## Private data` | If the workspace holds other people's personal data | What it holds, and how to keep it out of public places (R10.08) |
| `## Next time` | After every set-up | The exact sentence the person says to start the next run (R10.09) |

There's no header and no other fixed part. `AGENTS.md` is an open format: plain Markdown, with no fields that have to be there [[AGENTS.md]](../../research/citations.md#agents-md).

## The rules

| Rule | Checked by |
|---|---|
| It's at the top of the workspace and is called `AGENTS.md`, in these capitals | [`check.py`](../fsd/FSD-006-check.md), rule `entry` |
| It has at least one link to something in the workspace | Rule `entry` |
| It fits its [budget](../../decisions/0005-size-budgets.md) | Rule `size` |
| Every link leads somewhere | [`check_links.py`](../fsd/FSD-003-check-links.md) |
| It holds no facts, no client details and no steps of one task. Those go in the files it links to | A person. No script can tell a rule from a fact |

A folder further down may have an `AGENTS.md` of its own. That folder is then a workspace of its own, and is checked separately.

## Pointer files

Some agents look for another file name. Give them a file with that name and one line in it:

```text
@AGENTS.md
```

In a folder further down, the line gives the way there, such as `@../AGENTS.md`. A shortcut (symbolic link) to `AGENTS.md` is fine too.

Never copy the text. Two copies drift apart as soon as one is changed (R1.08). `check.py` reports any Markdown file that repeats more than half of the entry file's lines.

Add a pointer file only for an agent the person uses.
