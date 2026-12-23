---
status: approved
approved-by: "@raju-h"
approved-on: 2026-12-23
owner: "@raju-h"
last-reviewed: 2026-12-23
---

# Preset format

A ready-made workspace for one kind of work, inside the skill. The agent copies it, asks a few questions and fits it to the person.

## The folder

```text
video/
├── preset.md        about the preset: read by the agent, never copied
├── entry.md         becomes the workspace's AGENTS.md
├── kit/             rules and templates, with gaps to fill in
└── flow/            the stages, each with its brief
```

Everything except `preset.md` is copied. `entry.md` gets its real name only then: agents read the `AGENTS.md` closest to where they work [[AGENTS.md]](../../research/citations.md#agents-md), and inside the skill nobody should take it for their own instructions.

## `preset.md`

```markdown
---
preset: video
layout: flow
for: Video editors and YouTubers
reviewed-by: Alex Example
reviewed-on: 2027-02-01
tried-by: nobody yet
personal-data: no
---

# Video

Plans, scripts and prepares a video. The person films and cuts it.

## Sources

- [How video production works, in five stages](https://example.com/guide)

## Check first

None.

## Ask

1. What is the channel about, and who watches it?
2. How should it sound? Paste something you wrote and like.
3. Where are your footage and your editing project?

## Sets up

- `media/`, if there's no folder for footage yet.
- `runs/`

## Protected files

Footage and editing projects, which are always protected.

## Limits

It doesn't cut footage, and it uploads nothing.
```

| Field | What it says |
|---|---|
| `preset` | Its name, the same as its folder |
| `layout` | The main layout: `flow`, `registry` or `sourcebook` |
| `for` | Who it's for |
| `reviewed-by`, `reviewed-on` | The person who read and accepted it, and when. Without both, it doesn't ship (R10.03) |
| `tried-by` | Who from the field has used it, such as "a video editor, 2027-02-03", or `nobody yet` |
| `personal-data` | `yes` if a workspace made from it holds other people's personal data. Then `entry.md` has a "Private data" part (R10.08) |

| Part | What it holds |
|---|---|
| `## Sources` | At least one link to a published source for the steps (R10.03) |
| `## Check first` | A link to each outside rule to check before the work starts, such as the law on marketing email, or `None.` (R10.13) |
| `## Ask` | At most seven questions. The answers fill the kit |
| `## Sets up` | Folders to make that would be empty in the skill, and listings with their fields |
| `## Protected files` | Kinds this field adds to the ones that are [always protected](move-list.md#protected-files), or a line that says there are none |
| `## Limits` | What it doesn't do |

The header follows the [common rules](listing.md#the-header).

## The rules

| Rule | Checked by |
|---|---|
| All fields and parts are there, and the name is the folder's name | A test in this repo |
| It fits its [budget](../../decisions/0005-size-budgets.md), all files together | A test in this repo |
| A workspace made from it passes every tool that has something to check there | A test that copies it, then runs them |
| An agent finds its way in that workspace | The cold-start test, by a person |
| It scores or ranks nobody, gives no legal, medical, tax or investment advice, and sends nothing (R10.07) | The [preset checklist](../../contributing/feature-lifecycle.md#presets), by a person |

## Gaps to fill

A gap in the kit is a line or a list item that starts with `Fill in:` and says what belongs there:

```markdown
# Voice

Fill in: how the channel sounds, in three lines, from the answer to question 2.
```

After set-up, no such line is left, and [`check.py`](../fsd/FSD-006-check.md) reports any that is. If the person skipped a question, the agent writes down what it assumed instead.
