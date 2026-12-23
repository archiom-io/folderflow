---
status: approved
approved-by: "@raju-h"
approved-on: 2026-12-23
owner: "@raju-h"
last-reviewed: 2026-12-23
---

# FSD-007: Runs and status, `new_run.py` and `status.py`

| | |
|---|---|
| Requirements | R6.02, R6.03, R10.10 |
| Part of | The tools |
| Built in | Not yet |

## 1. Purpose and scope

`new_run.py` makes the folder for a run and writes down what goes in. `status.py` shows where every run stands. Neither starts any work: the agent does the stages, and people decide at the gates.

## 2. Behaviour

### Starting a run

| ID | Statement | Requirement |
|---|---|---|
| FSD-007.1 | `new_run.py FOLDER NAME` makes `runs/NAME/` with an `inputs/` folder and a [`run.md`](../formats/run-record.md), and says which brief comes first | R6.03 |
| FSD-007.2 | It records every brief of the flow, everything a brief links to under Reads, everything in `inputs/`, and every file after `--input` | R6.03 |
| FSD-007.3 | A file is recorded with the SHA-256 hash of its content. A file over the limit in [section 6](#6-limits-it-has-to-keep) is recorded with its size and date, and the record says why | R6.03, R10.10 |
| FSD-007.4 | A folder is recorded as one line: the number of files in it and one hash of the whole list | R6.03 |
| FSD-007.5 | It never changes a run that has begun. A name that's taken stops it with exit code 2, even if only capitals differ. A folder that holds nothing but `inputs/` isn't a run yet, and is filled in | R6.03 |
| FSD-007.6 | With `--input`, files can be added to the record of an existing run. Lines that are there stay as they are | R6.03 |
| FSD-007.7 | A name that wouldn't work on Windows stops it with exit code 2 | R2.06 |
| FSD-007.8 | If the workspace has several flows, `--flow` has to say which one. If it has one, that one is used | R6.03 |

### Seeing where runs stand

| ID | Statement | Requirement |
|---|---|---|
| FSD-007.9 | For every run, `status.py` shows each stage as passed, failed with its reason, waiting, next, or not started | R6.02 |
| FSD-007.10 | A stage that has files but no verdict is waiting, and the tool says for whom: a person, a script or a model | R6.02 |
| FSD-007.11 | It decides from files and verdicts only, and changes nothing | R6.02 |
| FSD-007.12 | It says which inputs have changed or gone since the run began. Places that the flow itself writes to are left out | R6.03 |
| FSD-007.13 | A failed or waiting stage is an answer, not a problem: the exit code is 0. It's 1 if a verdict or a record can't be read, or if there are no runs | R6.02 |
| FSD-007.14 | A run without a record is shown, and the tool says that its inputs are unknown | R6.02 |
| FSD-007.15 | Both tools handle one workspace. A folder further down with its own `AGENTS.md` is skipped and named | R2.08 |

## 3. Inputs and outputs

- **`new_run.py` reads** the flow's briefs and every file it records. It **writes** one folder in `runs/`.
- **`status.py` reads** the briefs, the run records, the verdicts and the recorded inputs. It **writes** nothing.

**The hash of a folder.** For each file in it, sorted by path, one line: the path inside the folder, a tab, and the file's own hash. A large file counts with its size alone, so that a copied folder doesn't look changed. The SHA-256 hash of all these lines, in UTF-8 with `\n` line ends, is the folder's.

**When a large file counts as changed.** If its size differs, it changed. If only its date differs, by more than two seconds, the tool says just that. Some disks, such as USB sticks, keep dates only to two seconds [[Windows file times]](../../research/citations.md#windows-file-times).

## 4. Errors and exit codes

| Situation | Exit code | Message |
|---|---|---|
| The run exists | 2 | `2027-w02: this run exists already. Pick another name, or add files to it with --input` |
| Only capitals differ | 2 | `2027-W02: there is already a run called 2027-w02` |
| A name Windows can't use | 2 | `tour: part 1: this name contains a colon. Pick one like 2027-01-studio-tour` |
| No flow | 2 | `my-clients: there is no flow in this workspace` |
| Several flows | 2 | `there is more than one flow. Add --flow with one of: invoices, outreach` |
| An input from elsewhere | 2 | `--input /home/kai/tour.mp4: this is outside the workspace. Copy it in first` |
| An unclear verdict | 1 | `` runs/2027-w02/02-draft/verdict.md:1: the first line has to be `pass` or `fail: ` and the reason, and nothing else. `` |
| Nobody knows the flow | 1 | `` runs/2027-w02: nothing says which flow this run belongs to. Add `flow:` to its run.md. `` |
| No runs | 1 | `my-clients: no runs, so nothing was checked` |

## 5. Edge cases

| Case | Statement |
|---|---|
| Nothing to work on | FSD-007.13 |
| File names with spaces, or in another script | FSD-002.14 |
| Names that differ only in upper and lower case | FSD-007.5 |
| Very large files, or very many files | FSD-007.3, FSD-007.4 |
| A shortcut that leads outside the workspace | FSD-002.11. As an input, it stops the tool with exit code 2 |
| No Python on the computer | The agent makes the folder and writes the record by hand. It lists size and date, and the reason |
| The `runs/` folder is ignored by git, to keep it private | FSD-002.7. `--include-ignored` includes it. `new_run.py` never overwrites a run, ignored or not |
| A stage that the flow no longer has | It's shown with its verdict, like any other |

## 6. Limits it has to keep

- **A file over 16 MB counts as large** (16,777,216 bytes). Hashing took about three seconds per gigabyte on our test computer, so one hour of footage would hold up every run. Notes, transcripts and most PDFs stay well below the limit.
- `new_run.py` writes only inside `runs/`. `status.py` writes nothing.

## 7. Tests

| Statement | Test |
|---|---|
| FSD-007.1 | `tests/test_new_run.py`, `test_a_run_gets_its_folder_and_record` |
| FSD-007.2 | `tests/test_new_run.py`, `test_everything_that_goes_in_is_recorded` |
| FSD-007.3 | `tests/test_new_run.py`, `test_a_hash_for_small_files_and_a_reason_for_large_ones` |
| FSD-007.4 | `tests/test_new_run.py`, `test_a_folder_is_one_line` |
| FSD-007.5 | `tests/test_new_run.py`, `test_a_run_that_exists_is_left_alone`, `test_a_folder_with_only_inputs_is_filled_in` |
| FSD-007.6 | `tests/test_new_run.py`, `test_inputs_can_be_added_later` |
| FSD-007.7 | `tests/test_new_run.py`, `test_names_have_to_work_on_windows` |
| FSD-007.8 | `tests/test_new_run.py`, `test_several_flows_need_a_choice` |
| FSD-007.9 | `tests/test_status.py`, `test_every_state_is_shown` |
| FSD-007.10 | `tests/test_status.py`, `test_a_waiting_stage_says_for_whom` |
| FSD-007.11 | `tests/test_status.py`, `test_status_changes_nothing` |
| FSD-007.12 | `tests/test_status.py`, `test_changed_inputs_are_named`, `test_the_flow_s_own_changes_are_left_out` |
| FSD-007.13 | `tests/test_status.py`, `test_a_failed_stage_is_no_error`, `test_no_runs_is_a_failure` |
| FSD-007.14 | `tests/test_status.py`, `test_a_run_without_a_record_is_shown` |
| FSD-007.15 | `tests/test_status.py`, `test_a_workspace_inside_is_skipped` |

## 8. Examples

Start a run:

```bash
python3 new_run.py studio-channel 2027-01-studio-tour
```

```text
Wrote runs/2027-01-studio-tour/run.md: 9 inputs. Next: flow/01-idea/BRIEF.md
```

See where it stands two days later:

```bash
python3 status.py studio-channel
```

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

A name that's taken:

```text
new_run.py: error: 2027-01-Studio-Tour: there is already a run called 2027-01-studio-tour
```

## 9. Open questions

- None.

## 10. Change log

| Date | Change |
|---|---|
| 2026-12-23 | First draft |
| 2026-12-23 | Approved by @raju-h |
