---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-23
---

# Success metrics

How we'll know folderflow works. Each metric says how it's measured, the target, and when we check. Targets for unmeasured things are **hypotheses**: the first measurement may change them, and the change gets written down here.

## Correctness (checked every CI run from v0.1.0)

| ID | Metric | How measured | Target |
|---|---|---|---|
| SM-01 | Tools fail closed | Tests feed each tool a missing folder, an empty folder, an unknown flag and a flag with no value | Every case exits non-zero; 100% |
| SM-02 | Requirements covered | Generated traceability: every must-have requirement has a test | No gaps at a release |
| SM-03 | Self-check | The link checker and validator run on this repo | Zero findings on `main` |
| SM-04 | Skill is valid | The Agent Skills reference validator | Passes; `SKILL.md` under 500 lines |
| SM-05 | Language coverage | Fixtures include Chinese, Spanish and German text, and file names with spaces | All tools pass them |
| SM-13 | Agent install test | A scripted check per agent: install the skill, open an example workspace, run the cold-start test | An agent is listed as **tested** only after it passes; re-run at each release |
| SM-14 | Works without Python | The cold-start test on a machine without Python, at each release | Passes, and every check that couldn't run is reported as not run |
| SM-15 | Protected files stay put | Adopt mode runs on a stand-in video project. Every protected file's path, size and hash is compared before and after | Identical for every file |

## Usefulness (checked at the evaluation milestone, M7)

| ID | Metric | How measured | Target (hypothesis) |
|---|---|---|---|
| SM-06 | Task success vs a single long prompt | Evaluation suite: same tasks, at least two model families, with one task set for each of the first three presets | folderflow is at least as successful on every task type. Any loss is published |
| SM-07 | Tokens per task | Same evaluation | Lower than the single long prompt on multi-stage tasks |
| SM-08 | Cold-start test | An agent with no memory, given only a workspace, answers where it is, what's next and what state the work is in | Passes on every example workspace |
| SM-09 | Human edits caught early | Gate failures and edits recorded in run folders | Most fixes happen at the stage where the problem started. Measured, then a target set |
| SM-16 | Presets work for their field | Someone from the field, who doesn't use a terminal, sets up a preset and finishes one run with only the docs to help. Checked before each release that adds presets | Done once for every preset, or the preset says nobody from the field has tried it |

## Project health (reviewed at each release)

| ID | Metric | How measured | Target |
|---|---|---|---|
| SM-10 | Contribution path works | PRs from first-time contributors that merge without being redone | Tracked from v0.1.0; target set after 10 such PRs |
| SM-11 | Issues answered | Time from a new issue to its first maintainer response | Tracked; target set at v0.2.0 |
| SM-12 | No duplicate fixes | Open PRs that fix the same reported problem in different ways | At most one per problem; the issue names the requirement first |
| SM-17 | Which presets people want | Requests per kind of work, from the preset form | Tracked from v0.1.0. Together with offers to test, it decides the order of the presets planned for v0.3.0 and v0.4.0 |

## What we don't count

Stars, forks and downloads. They're easy to see but don't show whether folderflow helps anyone. If we report them, it will be next to the metrics above, never instead of them.
