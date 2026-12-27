---
status: approved
approved-by: "@raju-h"
approved-on: 2026-12-27
owner: "@raju-h"
last-reviewed: 2026-12-27
---

# Components

Every part of folderflow: where it lives, what its one job is, and which spec says how it behaves.

> **Not every part is built yet.** What's finished is in the [changelog](../../CHANGELOG.md), and the dates of the rest are in the [roadmap](../product/roadmap.md).

## The skill

Everything a person installs is in one folder, `skills/folderflow/`:

```text
skills/folderflow/
├── SKILL.md            where the agent starts
├── references/         one page per task, read when needed
├── scripts/            the tools
└── assets/
    ├── templates/      an empty file of each kind
    └── presets/        ready-made workspaces
```

| Part | Its job | Spec | Planned |
|---|---|---|---|
| `SKILL.md` | Say when to use folderflow, and lead to everything else | [FSD-001](../specs/fsd/FSD-001-skill-method.md) | M4 |
| `references/` | Explain one task per page | [FSD-001](../specs/fsd/FSD-001-skill-method.md#3-inputs-and-outputs) | M4 |
| `assets/templates/` | Give the agent something to copy | [The formats](../README.md#specs-how-each-part-behaves) | M4 |
| `assets/presets/` | Hold one ready-made workspace per kind of work | [Preset format](../specs/formats/preset.md) | M4 for the first three |

## The tools

All in `skills/folderflow/scripts/`:

| File | Its job | Spec | Planned |
|---|---|---|---|
| `_common.py` | What every tool shares: arguments, finding files, reading Markdown and headers, reporting | [FSD-002](../specs/fsd/FSD-002-cli-common.md) | M4 |
| `check_links.py` | Does every link lead somewhere? | [FSD-003](../specs/fsd/FSD-003-check-links.md) | M4 |
| `build_listing.py` | Make and refresh listings | [FSD-004](../specs/fsd/FSD-004-build-listing.md) | M5 |
| `verify_quotes.py` | Is every quote in its source? | [FSD-005](../specs/fsd/FSD-005-verify-quotes.md) | M5 |
| `check.py` | Does the workspace follow the rules? | [FSD-006](../specs/fsd/FSD-006-check.md) | M5 |
| `new_run.py`, `status.py` | Start a run, and show where every run stands | [FSD-007](../specs/fsd/FSD-007-status-and-runs.md) | M5 |

```mermaid
flowchart TD
    links[check_links.py] --> common[_common.py]
    listing[build_listing.py] --> common
    quotes[verify_quotes.py] --> common
    check[check.py] --> common
    run[new_run.py] --> common
    status[status.py] --> common
```

In words: every tool uses `_common.py`, and no tool uses another tool. So each one can be read, tested and changed alone.

## Optional parts

| Part | Its job | Planned |
|---|---|---|
| `adapters/` | Connect folderflow to one agent, for example to run `check.py` by itself. The only place where an agent may be named (R1.09) | Later (R6.04) |
| A viewer | Draw a workspace as a picture | v0.2.0 (R7.01, R7.02) |

## Looking after the project

These stay in this repository and aren't part of the skill:

| Part | Its job | There? |
|---|---|---|
| `tests/` | Prove what the specs say: [test plan](../specs/test-plan-v0.1.md) | Yes, and it grows with the code |
| `tools/` | Check commits, build the traceability table, run all checks in Docker, and build the ZIP of a release | Yes |
| `.github/` | Issue forms, the pull request template, and the checks that run on every pull request | Yes |
| `evals/` | Measure whether folderflow helps | Planned for M7 |

## Adding a part

1. It starts as an issue and takes the [feature lifecycle](../contributing/feature-lifecycle.md).
2. **One job, one file.** If the job is one that a tool already has, change that tool instead.
3. It gets a spec before any code, and a line on this page.
4. A new tool uses `_common.py` and keeps the [command-line conventions](../specs/cli-conventions.md).
