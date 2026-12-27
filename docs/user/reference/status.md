---
status: draft
type: reference
owner: "@raju-h"
last-reviewed: 2026-12-27
---

# Run status

`status.py` shows where every run stands: what passed, what failed and why, and who has to look next. It also names what has changed since a run began. It changes nothing, and never uses the internet.

> **Not released yet.** The first release is planned as milestone M6 in the [roadmap](../../product/roadmap.md). For now, you get it by [downloading this repository](https://github.com/archiom-io/folderflow).

**Don't use a terminal?** Ask your agent: "Where do my runs stand?"

## Start it

It needs Python 3.11 or later, and nothing else.

```bash
python3 skills/folderflow/scripts/status.py studio-channel
```

On Windows, start the line with `py` instead of `python3`. In place of `studio-channel`, name your own folder.

| Flag | What it does |
|---|---|
| `--json` | Prints the result for a program instead of a person |
| `--allow-empty` | A folder without runs is fine |
| `--include-templates` | Looks into folders called `templates` or `presets` too |
| `--include-ignored` | Reads the files that git ignores too. You need it if git ignores your `runs/` folder |
| `--version`, `--help` | Shows the version, or how to use the tool |

## Read the result

```text
runs/2027-01-studio-tour: stopped at 02-script
  01-idea: passed
  02-script: failed: it takes eleven minutes to read aloud
  03-clip-notes: not started
  04-edit-plan: not started
  05-publish: not started
  Since this run began:
    kit/voice.md has changed.

0 findings. Checked 1 run.
```

The script failed its check, so the run waits there until somebody corrects it. `kit/voice.md` isn't what it was when the run began. You decide whether that matters for this video.

| Word | What it means |
|---|---|
| `passed` | The stage is done, and its check said yes |
| `failed` | Its check said no. The reason stands behind it |
| `waiting for a person`, `a script` or `a model` | There are files, but no verdict yet. This is who checks |
| `next` | Everything before it has passed. It can begin |
| `not started` | Its turn hasn't come |

A failed or a waiting stage is an answer, not a problem of the tool. It stops with 0 then: see [exit codes](exit-codes.md).

## What it finds

| Message | What to do |
|---|---|
| `the first line has to be` | Start the verdict with `pass`, or with `fail: ` and the reason |
| `nothing says which flow this run belongs to` | Add `flow:` and the folder's name to the top of the run's `run.md` |
| `there is no such flow` | Correct the name after `flow:` |
| `Its inputs are unknown` | The run has no list of what went in, so nothing could be compared |
| `has another date, but the same size` | A large file was saved or copied again. Look at it if you're not sure |
| `no runs, so nothing was checked` | [Start a run](new-run.md) first, or add `--include-ignored` |

## What it doesn't show

- **Whether somebody is still working.** A stage that was left halfway has files and no verdict, so it's shown as waiting too.
- **What changed in a file.** It only says that something did.

The exact rules are in the [spec of runs and status](../../specs/fsd/FSD-007-status-and-runs.md).
