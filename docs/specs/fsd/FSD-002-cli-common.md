---
status: approved
approved-by: "@raju-h"
approved-on: 2026-12-23
owner: "@raju-h"
last-reviewed: 2026-12-23
---

# FSD-002: What all tools have in common

| | |
|---|---|
| Requirements | R2.01, R2.02, R2.03, R2.04, R2.05, R2.06, R2.07, R2.08 |
| Part of | Every tool, through the shared module `_common.py` |
| Built in | Not yet |

## 1. Purpose and scope

What each tool does before and after its own job: read the arguments, find the files, skip what it must and report the result. The tools' own checks are in FSD-003 to FSD-007. Flags and output formats are in the [command-line conventions](../cli-conventions.md).

## 2. Behaviour

| ID | Statement | Requirement |
|---|---|---|
| FSD-002.1 | Without a folder, or with a path that doesn't exist or isn't a folder, the tool stops with exit code 2 | R2.01 |
| FSD-002.2 | An unknown or shortened flag, a flag without its value, or an extra argument stops the tool with exit code 2 | R2.01 |
| FSD-002.3 | If there was nothing to check, the tool says so and exits with 1. With `--allow-empty` it exits with 0 | R2.02 |
| FSD-002.4 | One finding or more means exit code 1. None means 0 | R2.01 |
| FSD-002.5 | A text file that can't be read is a finding, and the rest is still checked. That's a file that can't be opened, isn't UTF-8 or is over 10 MB | R2.01 |
| FSD-002.6 | The tool uses only the standard library. On a Python before 3.11 it says which version it needs and exits with 2 | R2.03 |
| FSD-002.7 | Inside a git repository, files that git ignores are skipped and named. Tracked files are always checked, even if a rule would ignore them. `--include-ignored` turns the skipping off | R2.04 |
| FSD-002.8 | Outside a git repository, no file is skipped because of git. The same goes if git isn't installed or refuses to answer, and then the tool says so | R2.04 |
| FSD-002.9 | Asking git never starts a program that the folder's own git settings name | R2.08 |
| FSD-002.10 | Folders called `templates` or `presets` are skipped and named. `--include-templates` includes them | R2.05 |
| FSD-002.11 | The tool never follows a shortcut. It names each one it skipped | R2.08 |
| FSD-002.12 | A folder with its own `.git` is skipped and named, unless it's the folder the tool was started on | R2.08 |
| FSD-002.13 | The tool neither reads nor writes outside the workspace, whatever a file or a flag says | R2.08 |
| FSD-002.14 | File names and text in any script work. The output is UTF-8, whatever language the computer uses | R2.06 |
| FSD-002.15 | The same files give the same output on every system: sorted, with forward slashes | R2.07 |
| FSD-002.16 | `--json` prints one object in the [documented form](../cli-conventions.md#json) and nothing else | R2.07 |
| FSD-002.17 | A [header](../formats/listing.md#the-header) is read as its format says. A header that breaks those rules is a finding in every tool that needs it | R2.06 |
| FSD-002.18 | A file is written under a temporary name in the same folder and then swapped in. If the tool is stopped halfway, the old file is still there | R4.03 |
| FSD-002.19 | A file made to confuse the tool, such as one full of half-open tags or brackets, takes no longer than any other file of its size | R2.08 |

## 3. Inputs and outputs

- **Reads:** the folder it's given, and git's answer to which files it ignores.
- **Writes:** only what the tool's own spec says.
- **Asks git** two read-only questions: which files it lists, and which it ignores. The setting `core.fsmonitor` can name a program for git to start, and git itself warns against using it in a folder from someone you don't trust [[git security]](../../research/citations.md#git-security). So the tools switch that setting off for their own questions, and pass none of the `GIT_…` settings of the computer on.

## 4. Errors and exit codes

| Situation | Exit code | Message |
|---|---|---|
| The folder isn't there | 2 | `my-clients: there is no folder with this name` |
| It's a file | 2 | `notes.md: this is a file, not a folder` |
| Unknown flag | 2 | `unrecognized arguments: --quick` (Python's own words) |
| Python is too old | 2 | `folderflow needs Python 3.11 or later. This is Python 3.9.` |
| Nothing to check | 1 | `my-clients: no Markdown files, so nothing was checked` |
| A file isn't UTF-8 | 1 | `notes/old.md: this file isn't UTF-8 text. Save it again as UTF-8.` |
| A file is too big | 1 | `notes/log.md: this file is over 10 MB, so it wasn't read. Split it, or keep it out of the workspace.` |

After a wrong use, the tool also prints how to use it. Both go to standard error.

## 5. Edge cases

| Case | Statement |
|---|---|
| Nothing to work on | FSD-002.3 |
| File names with spaces, or in another script | FSD-002.14 |
| Names that differ only in upper and lower case | Both are checked, each under its own name. The [`collision` rule](FSD-006-check.md) reports them |
| Very large files, or very many files | FSD-002.5, and the limits below |
| A shortcut that leads outside the workspace | FSD-002.11, FSD-002.13 |
| No Python on the computer | The tools can't run. [FSD-001](FSD-001-skill-method.md) says what the agent does then |
| Everything is ignored by git | FSD-002.3. The skipped names show why |
| The folder is inside a bigger git repository | FSD-002.7 |

## 6. Limits it has to keep

- **Time:** 5,000 notes with 30,000 links in under 30 seconds on an ordinary laptop. A trial version needed 5.
- **Memory:** it reads one file at a time, none over 10 MB.
- **Odd files:** no file of 60 KB takes longer than a second. A first trial version needed 46 for one full of half-open tags, so this has to be built in from the start.
- **Never:** use the network, start a program other than git, or change anything in git.

## 7. Tests

| Statement | Test |
|---|---|
| FSD-002.1 | `tests/test_common.py`, `test_missing_folder_stops`, `test_file_instead_of_folder_stops`. For every tool |
| FSD-002.2 | `tests/test_common.py`, `test_wrong_arguments_stop`. For every tool |
| FSD-002.3 | `tests/test_common.py`, `test_nothing_to_check_is_a_failure`, `test_empty_can_be_allowed`. For every tool |
| FSD-002.4 | `tests/test_common.py`, `test_exit_code_follows_the_findings` |
| FSD-002.5 | `tests/test_common.py`, `test_unreadable_file_is_a_finding` |
| FSD-002.6 | `tests/test_repo_rules.py`, `test_tools_import_only_the_standard_library`; `tests/test_common.py`, `test_old_python_gets_a_clear_message` |
| FSD-002.7 | `tests/test_common.py`, `test_ignored_files_are_skipped`, `test_tracked_files_are_always_checked` |
| FSD-002.8 | `tests/test_common.py`, `test_outside_git_nothing_is_skipped`, `test_without_git_everything_is_checked` |
| FSD-002.9 | `tests/test_common.py`, `test_git_settings_cannot_start_a_program` |
| FSD-002.10 | `tests/test_common.py`, `test_template_folders_are_skipped`, `test_template_folders_can_be_included` |
| FSD-002.11 | `tests/test_common.py`, `test_shortcuts_are_reported_and_not_followed` |
| FSD-002.12 | `tests/test_common.py`, `test_repository_inside_is_skipped` |
| FSD-002.13 | `tests/test_common.py`, `test_nothing_outside_is_read_or_written` |
| FSD-002.14 | `tests/test_common.py`, `test_names_and_text_in_any_script` |
| FSD-002.15 | `tests/test_common.py`, `test_output_is_sorted_and_has_forward_slashes` |
| FSD-002.16 | `tests/test_common.py`, `test_json_has_the_documented_form`. For every tool |
| FSD-002.17 | `tests/test_common.py`, `test_header_values`, `test_broken_headers_are_findings` |
| FSD-002.18 | `tests/test_common.py`, `test_a_stopped_write_leaves_the_old_file` |
| FSD-002.19 | `tests/test_common.py`, `test_odd_files_do_not_slow_it_down`. For every tool |

"For every tool" means that one test runs all six.

## 8. Examples

It works:

```bash
python3 check_links.py my-clients
```

```text
0 findings. Checked 9 files, 13 links.
Skipped (a template folder): kit/templates.
```

Nothing to check, so it fails:

```bash
python3 check_links.py photos
```

```text
0 findings. Checked 0 files, 0 links.
photos: no Markdown files, so nothing was checked
```

## 9. Open questions

- Do people need to name template folders of their own? The lead maintainer decides after the alpha (M4), from what testers ran into.

## 10. Change log

| Date | Change |
|---|---|
| 2026-12-23 | First draft |
| 2026-12-23 | Approved by @raju-h |
