---
status: approved
approved-by: "@raju-h"
approved-on: 2026-12-23
owner: "@raju-h"
last-reviewed: 2026-12-23
---

# Run record format: `run.md`

What went into one run, written down before it starts. Later you can see exactly what the result was made from, and whether any of it has changed since.

## The run folder

Everything one run makes goes into one folder:

```text
runs/2027-01-studio-tour/
├── run.md              what went in
├── inputs/             what the person brought for this run
├── 01-idea/            what the first stage wrote, and its verdict
└── 02-script/
```

- **Its name** is up to the person. We suggest the year, the month and a word or two, so that runs sort by date. It has to be a name that Windows accepts too: no `: ? * < > | "`, for example.
- **A run writes only to its own folder**, never to another run's (R6.03). If a stage also adds to a collection, its brief says so in the [write scope](brief.md#the-write-scope).
- **Finished runs stay as they are.** To do the work again, start a new run.

## An example

```markdown
---
flow: flow
started: 2027-01-11
---

# 2027-01-studio-tour

## Inputs

| File | Recorded as |
|---|---|
| [flow/01-idea/BRIEF.md](../../flow/01-idea/BRIEF.md) | sha256:69c3bb830856f6ef19396333b4b76823a28d19f30cf5eb66e4fd9182360a92dd |
| [kit/voice.md](../../kit/voice.md) | sha256:3025495c2ffc3344683ed0fd4c5bd794986489d9837926c621d278d137f42e69 |
| [runs/2027-01-studio-tour/inputs/notes.md](inputs/notes.md) | sha256:57e293822c09916c496199a762b62060f627041fff68f9642f79e85bbfd0461a |
| [media/tour.mp4](../../media/tour.mp4) | size:2147483648 modified:2027-01-10T14:03:22Z (over 16 MB) |
```

The [header](listing.md#the-header) says which flow the run belongs to, as a path from the top of the workspace, and the day it started.

## How an input is recorded

| Recorded as | For |
|---|---|
| `sha256:…` | A file. The 64 characters are a fingerprint of its content (its SHA-256 hash): change one letter, and they change |
| `size:… modified:… (over 16 MB)` | A large file, such as footage. Reading all of it would take too long, so its size in bytes and its date are recorded instead. The date is in UTC |
| `files:… sha256:…` | A folder: how many files it holds, and one fingerprint of the whole list |
| `size:… modified:… (no Python)` | Any file, when an agent writes the record by hand |
| `files:… (no Python)` | A folder, when an agent writes the record by hand |

The size limit is set in [FSD-007](../fsd/FSD-007-status-and-runs.md#6-limits-it-has-to-keep), which also says how the fingerprint of a folder is made.

## What gets recorded

1. Every brief of the flow. The instructions are part of what went in.
2. Every file or folder that a brief links to under Reads.
3. Everything in the run's `inputs/` folder.
4. Anything the person names, such as a clip in `media/`.

[`new_run.py`](../fsd/FSD-007-status-and-runs.md) makes the folder and the record. Without Python, the agent makes both by hand.

## What it can't tell

- **Which inputs a stage really used.** The record shows what was there for it to read.
- **Whether a large file changed** in a way that kept its size and its date. Inside a folder that's recorded as one line, only its size counts.
- **Why a date differs.** Copying a folder can change the dates of its files. The tools then say that the date differs, not that the file changed.
