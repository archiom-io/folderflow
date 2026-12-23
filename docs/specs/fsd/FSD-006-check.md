---
status: approved
approved-by: "@raju-h"
approved-on: 2026-12-23
owner: "@raju-h"
last-reviewed: 2026-12-23
---

# FSD-006: Rule check, `check.py`

| | |
|---|---|
| Requirements | R6.01, and the checks of R1.01 to R1.08, R1.11, R10.01 and R10.04 |
| Part of | The tools |
| Built in | Not yet |

## 1. Purpose and scope

It checks one workspace against the rules that a script can judge. The rules a script can't judge stay in the skill's text, each with its reason: see [what we enforce in code](../../decisions/0006-enforce-in-code.md). It changes nothing.

## 2. Behaviour

There are nine rules. One run checks them all.

| ID | Rule | Statement | Requirement |
|---|---|---|---|
| FSD-006.1 | All | Every rule runs, even if another one found something. Each finding carries the name of its rule | R6.01 |
| FSD-006.2 | `entry` | The workspace has an `AGENTS.md` at the top, and it links to something in the workspace | R1.01 |
| FSD-006.3 | `entry` | No other Markdown file repeats more than half of the entry file's lines | R1.08 |
| FSD-006.4 | `size` | The entry file and every brief fit their [budget](../../decisions/0005-size-budgets.md) | R1.01 |
| FSD-006.5 | `depth` | No router leads to another router. The entry file is the exception: it may lead to a listing | R1.02 |
| FSD-006.6 | `brief` | Every stage has a brief with the four parts, and each part has a list | R1.03 |
| FSD-006.7 | `brief` | Every line under Reads and Writes names a file or folder, as a link or as a path in `code` | R1.03 |
| FSD-006.8 | `brief` | The gate starts with who checks, and then says what has to be true | R1.05 |
| FSD-006.9 | `brief` | No two stages of a flow have the same number | R1.03 |
| FSD-006.10 | `write-scope` | Everything under Writes is in the stage's own folder of the run, or in a place the write scope links to | R1.04 |
| FSD-006.11 | `write-scope` | A write scope is never the whole workspace, `runs/`, or the flow | R1.04 |
| FSD-006.12 | `verdict` | The first line of every verdict is `pass` or `fail: ` and a reason | R1.05 |
| FSD-006.13 | `verdict` | No stage of a run has files unless every stage before it has passed | R1.05 |
| FSD-006.14 | `verdict` | A stage that passed has written what its brief says. This is checked only if the brief is still the one the run was started with | R1.05 |
| FSD-006.15 | `collision` | No two names in a folder are the same to Windows or a Mac | R1.07 |
| FSD-006.16 | `move-list` | Before the yes: the [seven rules](../formats/move-list.md#the-rules) of the move list hold | R1.06, R1.07, R10.04 |
| FSD-006.17 | `move-list` | After the moves: nothing is gone, sizes fit, and every link leads to the item it led to before | R1.11 |
| FSD-006.18 | `move-list` | A move list with a `finished` date is no longer checked | R1.11 |
| FSD-006.19 | `gap` | Outside `runs/`, no line or list item starts with `Fill in:`, the mark of an [open gap](../formats/preset.md#gaps-to-fill) | R10.01 |
| FSD-006.20 | All | A folder further down with its own `AGENTS.md` is skipped and named, because it's a workspace of its own | R2.08 |
| FSD-006.21 | All | As long as nothing on a move list has moved, only `move-list` and `collision` run, and the tool says so. The other rules are about a workspace that isn't there yet | R1.06 |

**What counts as a router** (FSD-006.5): the entry file, every listing, and any other Markdown file in which each paragraph, list item and table row has a link into the workspace, if there are at least two. Files in `runs/` are work, not routers.

**What counts as a flow:** a folder with numbered folders in it, if at least one of them has a `BRIEF.md` or the folder is called `flow`.

**When two names are the same** (FSD-006.15, FSD-006.16): Windows treats capital and small letters as the same [[Windows names]](../../research/citations.md#windows-names). So does a Mac by default, and it also treats an accent the same however it's stored [[APFS]](../../research/citations.md#apfs). We compare letter by letter after both steps. *Straße* and *Strasse* stay two names.

## 3. Inputs and outputs

- **Reads:** the entry file, the [briefs](../formats/brief.md), [verdicts](../formats/verdict.md), [run records](../formats/run-record.md) and the [move list](../formats/move-list.md), and the names and sizes of all files.
- **Writes:** nothing.

## 4. Errors and exit codes

| Situation | Exit code | Message |
|---|---|---|
| No entry file | 1 | `AGENTS.md: there is no entry file. Every workspace starts with an AGENTS.md at the top.` |
| It leads nowhere | 1 | `AGENTS.md: this file doesn't lead anywhere. Add a "Where to go" section with links.` |
| A copy | 1 | `CLAUDE.md: this looks like a copy of AGENTS.md. Replace its text with one line: @AGENTS.md` |
| Over budget | 1 | `AGENTS.md: this file is 5,490 bytes, and the limit is 4,096. Move details into a file it links to.` |
| Router to router | 1 | `index.md:3: this file only leads to other files, and so does more.md. Link to more.md from AGENTS.md instead.` |
| No brief | 1 | `flow/02-script: this stage has no brief. Add a BRIEF.md.` |
| A part is missing | 1 | `flow/02-script/BRIEF.md: nothing says what this stage writes. Add a "Writes" section with a list.` |
| Nobody checks | 1 | `` flow/02-script/BRIEF.md: the gate doesn't say who checks. Start its list with `Checker: person`, `Checker: script` or `Checker: model`. `` |
| Same number | 1 | `flow: 02-draft and 02-script have the same number, so their order isn't clear.` |
| Outside the write scope | 1 | `` flow/01-find/BRIEF.md:16: `../../clients/` isn't in this brief's "Write scope". Add it there, or write to `01-find/`. `` |
| Write scope too wide | 1 | `` flow/01-find/BRIEF.md:25: `../../` is too wide: a stage never writes to the whole workspace, to other runs or to its own instructions. `` |
| Unclear verdict | 1 | `` runs/2027-w02/02-draft/verdict.md:1: the first line has to be `pass` or `fail: ` and the reason, and nothing else. `` |
| Went on after a fail | 1 | `runs/2027-w02/02-draft/verdict.md: 03-follow-up has begun, but 02-draft failed its gate.` |
| Passed without output | 1 | `runs/2027-w02/02-draft/verdict.md: this stage passed, but 02-draft/messages/ isn't there.` |
| Names clash | 1 | `kit/voice.md: Windows and most Macs can't keep this next to Voice.md: only capitals or accents tell them apart. Rename one.` |
| No backup | 1 | `` _adopt/move-list.md: no backup is named. Stop here until `backup:` says where it is. `` |
| Protected file | 1 | `` _adopt/move-list.md:14: `photo.JPG` is protected: it's media. It has to stay where it is. `` |
| Two files, one name | 1 | `` _adopt/move-list.md:13: `readme.md` and `notes/bakery.md` would both end up as `clients/bakery.md`. `` |
| Moved too early | 1 | `` _adopt/move-list.md:13: `notes/bakery.md` has moved, but the list isn't approved. `` |
| Wrong item | 1 | `readme.md:3: this link led to notes/bakery.md, so it should lead to clients/bakery.md now. It leads to clients/cafe.md.` |
| A gap is left | 1 | `kit/voice.md:3: this gap isn't filled in yet: how the channel sounds, in three lines.` |
| A file is gone | 1 | `receipts/a.pdf: this file is gone: it isn't at its old place or at its new one.` |

## 5. Edge cases

| Case | Statement |
|---|---|
| Nothing to work on | An empty folder has no entry file: FSD-006.2 |
| File names with spaces, or in another script | FSD-002.14 |
| Names that differ only in upper and lower case | FSD-006.15 |
| Very large files, or very many files | Only their size is read |
| A shortcut that leads outside the workspace | FSD-002.11 |
| No Python on the computer | The agent goes through the rules by hand, and says which ones it couldn't check |
| A workspace without a flow, such as a plain registry | The rules about briefs and verdicts have nothing to look at. The others still run |
| An old run of a flow that has changed since | FSD-006.14: its outputs aren't compared with the new brief |

## 6. Limits it has to keep

- It never runs a script that a brief names.
- **It can't see who changed a file.** A stage that wrote outside its write scope goes unnoticed, unless a person looks.
- Its time limit is in [FSD-002](FSD-002-cli-common.md#6-limits-it-has-to-keep).

## 7. Tests

All in `tests/test_check.py`. Every rule has a workspace that passes and one that fails (R6.01).

| Statement | Test |
|---|---|
| FSD-006.1 | `test_every_rule_runs`, `test_findings_name_their_rule` |
| FSD-006.2 | `test_entry_file_is_there_and_leads_somewhere`, `test_missing_entry_file_fails` |
| FSD-006.3 | `test_a_pointer_file_passes`, `test_a_copy_fails` |
| FSD-006.4 | `test_a_file_at_its_budget_passes`, `test_one_byte_more_fails` |
| FSD-006.5 | `test_entry_to_listing_to_note_passes`, `test_router_to_router_fails` |
| FSD-006.6 | `test_a_whole_brief_passes`, `test_each_missing_part_fails` |
| FSD-006.7 | `test_a_line_without_a_file_fails` |
| FSD-006.8 | `test_a_gate_without_a_checker_fails`, `test_a_gate_without_a_condition_fails` |
| FSD-006.9 | `test_two_stages_with_one_number_fail` |
| FSD-006.10 | `test_writing_inside_the_scope_passes`, `test_writing_outside_the_scope_fails` |
| FSD-006.11 | `test_a_scope_that_is_too_wide_fails` |
| FSD-006.12 | `test_verdict_first_lines` |
| FSD-006.13 | `test_a_stage_after_a_fail_is_a_finding`, `test_a_stage_after_no_verdict_is_a_finding` |
| FSD-006.14 | `test_a_pass_without_its_output_fails`, `test_old_runs_survive_a_new_brief` |
| FSD-006.15 | `test_names_that_clash_fail`, `test_strasse_is_not_strasze` |
| FSD-006.16 | `test_a_good_move_list_passes`, `test_each_broken_move_list_fails`, `test_kinds_a_preset_adds_are_protected` |
| FSD-006.17 | `test_moved_links_lead_to_the_same_item`, `test_swapped_links_fail`, `test_a_lost_file_fails` |
| FSD-006.18 | `test_a_finished_move_list_is_left_alone` |
| FSD-006.19 | `test_an_open_gap_fails` |
| FSD-006.20 | `test_a_workspace_inside_is_skipped` |
| FSD-006.21 | `test_before_the_moves_only_the_rules_about_moving_run` |

## 8. Examples

It works:

```bash
python3 check.py my-clients
```

```text
0 findings. Checked 14 files, 3 stages, 1 run.
```

A stage began too early:

```text
runs/2027-w02/02-draft/verdict.md: 03-follow-up has begun, but 02-draft failed its gate.

1 finding. Checked 15 files, 3 stages, 1 run.
```

## 9. Open questions

- Are the names of the four parts of a brief a problem for people who don't write English? The lead maintainer decides after the alpha (M4), from what testers say.

## 10. Change log

| Date | Change |
|---|---|
| 2026-12-23 | First draft |
| 2026-12-23 | Approved by @raju-h |
