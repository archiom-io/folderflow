---
status: approved
approved-by: "@raju-h"
approved-on: 2026-12-23
owner: "@raju-h"
last-reviewed: 2026-12-23
---

# Verdict format: `verdict.md`

What a gate leaves behind. It says whether a stage passed, so that anyone can see where a run stands without asking.

## Where it is

In the run folder, next to the output it's about:

```text
runs/2027-01-studio-tour/
├── 01-idea/
│   ├── idea.md
│   └── verdict.md
└── 02-script/
    ├── script.md
    └── verdict.md
```

## Two examples

A pass:

```text
pass

Checked by Kai on 2027-01-11. The idea fits the channel.
```

A fail:

```text
fail: it takes eleven minutes to read aloud, and the limit is eight

Checked by a model in a new conversation on 2027-01-12.
```

## The rules

1. **The first line is the verdict alone:** `pass`, or `fail: ` followed by the reason. Lower case, nothing else on the line.
2. **The rest is free text.** Say who checked, when, and what they looked at. The tools read only the first line.
3. **Every gate leaves one.** A script's or model's verdict is written by whoever ran the check. When a person decides, the agent writes the file after their answer, and names them.
4. **No file means nobody has checked it yet.** It never means a pass.
5. **A `fail` stops the run at that stage.** Fix the output, check it again and replace the file.
6. **Going back?** If you redo a stage, delete its verdict and those of every stage after it. They were about something else.

## What the tools accept

| First line | Counts as |
|---|---|
| `pass` | Passed |
| `fail: two facts have no source` | Failed, with the reason |
| `PASS`, `passed`, `pass, with a comment`, `fail` without a reason, an empty line | Not passed, and a finding |

Spaces at the end of the line don't matter. Neither does the invisible mark some Windows apps put at the start of a file.

[`check.py`](../fsd/FSD-006-check.md) checks this with its rule `verdict`. The same rule reports a stage that began before the one before it had passed. [`status.py`](../fsd/FSD-007-status-and-runs.md) shows where every run stands.
