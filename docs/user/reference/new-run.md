---
status: draft
type: reference
owner: "@raju-h"
last-reviewed: 2026-12-27
---

# Start a run

`new_run.py` makes the folder for one run of your process, such as one video or one week of messages. It also writes down what goes in, so that you can see later whether something has changed. It never changes your other files, and never uses the internet.

> **Not released yet.** The first release is planned as milestone M6 in the [roadmap](../../product/roadmap.md). For now, you get it by [downloading this repository](https://github.com/archiom-io/folderflow).

**Don't use a terminal?** Ask your agent: "Start a new run for the studio tour."

## Start it

It needs Python 3.11 or later, and nothing else.

```bash
python3 skills/folderflow/scripts/new_run.py studio-channel 2027-01-studio-tour
```

On Windows, start the line with `py` instead of `python3`. First comes your own folder, then a name for the run. A name that starts with the year and the month keeps your runs in order.

| Flag | What it does |
|---|---|
| `--input PATH` | Records one more file or folder. Name it from the top of your folder. You can repeat the flag |
| `--flow FOLDER` | Says which flow to use, if your folder has several |
| `--json` | Prints the result for a program instead of a person |
| `--include-ignored` | Reads the files that git ignores too |
| `--version`, `--help` | Shows the version, or how to use the tool |

## Read the result

```text
Wrote runs/2027-01-studio-tour/run.md: 8 inputs. Next: flow/01-idea/BRIEF.md
```

The run has its folder now, with an empty `inputs/` for your own material. `run.md` lists the 8 files and folders that the work builds on. The first stage follows the brief at the end of the line.

**Something arrives later,** such as clips after the filming? Put it into the run's `inputs/` folder, and add it to the list:

```bash
python3 skills/folderflow/scripts/new_run.py studio-channel 2027-01-studio-tour --input runs/2027-01-studio-tour/inputs/clips.txt
```

## If it stops

| Message | What to do |
|---|---|
| `this run exists already` | Pick another name. To add a file to that run, use `--input` |
| `there is already a run called` | The names differ only in capital letters. Pick another one |
| `Pick one like 2027-01-studio-tour` | The name wouldn't work on Windows. Leave out the part in the message |
| `there is no flow in this workspace` | Did you name the right folder? A flow is a folder of numbered stages, each with a `BRIEF.md` |
| `there is more than one flow` | Add `--flow` and one of the names in the message |
| `which isn't there. Fix that first` | A brief names a file that's missing. Put it there, or correct the brief |
| `this is outside the workspace` | Copy the file into your folder first |
| `there is no such file or folder` | Check the path after `--input` |
| `this run has no run.md to add to` | Somebody made that run by hand. Start its `run.md` from the [run record format](../../specs/formats/run-record.md) |

The number the tool stops with is explained in [exit codes](exit-codes.md).

## Good to know

- **It records, it doesn't copy.** `run.md` holds a fingerprint of each file, not the file itself. It can tell you that a file has changed, but can't bring the old one back.
- **Files over 16 MB,** such as footage, are recorded with their size and date only. A fingerprint of those would take too long.
- **A run that has begun is never overwritten.**

Where each run stands: [run status](status.md). The exact rules are in the [spec of runs and status](../../specs/fsd/FSD-007-status-and-runs.md).
