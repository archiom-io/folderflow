---
status: draft
owner: "@your-github-name"
last-reviewed: YYYY-MM-DD
---

<!--
How to use this template:
1. Copy it to docs/specs/fsd/ as FSD-NNN-short-name.md, with the next free number.
2. Replace everything in {curly brackets}, and delete these comments.
3. Keep all ten sections. If one doesn't apply, write "None" and why.
Write what it does, not how the code works inside.
-->

# FSD-NNN: {name of the component}

| | |
|---|---|
| Requirements | {R2.01, R2.02} |
| Part of | {the skill, a tool, or a preset} |
| Built in | {not yet, or the version that shipped it} |

## 1. Purpose and scope

{What this component is for, in two sentences. Then what it deliberately doesn't do.}

## 2. Behaviour

<!-- One numbered statement per behaviour, each one testable. The numbers never change meaning. Mark a dropped statement as removed, and don't reuse its number. -->

| ID | Statement | Requirement |
|---|---|---|
| FSD-NNN.1 | {When the folder is empty, the tool exits with code 1 and says that nothing was checked.} | {R2.02} |
| FSD-NNN.2 | {...} | {...} |

## 3. Inputs and outputs

{What it reads and what it writes: files, flags and formats. Link the format specs instead of repeating them.}

## 4. Errors and exit codes

| Situation | Exit code | Message |
|---|---|---|
| {The folder doesn't exist} | {2} | {What the person reads, word for word} |

## 5. Edge cases

<!-- What happens in each of these? Point to a statement in section 2. -->

| Case | Statement |
|---|---|
| Nothing to work on | {FSD-NNN.1} |
| File names with spaces, or in another script | {...} |
| Names that differ only in upper and lower case | {...} |
| Very large files, or very many files | {...} |
| A shortcut that leads outside the workspace | {...} |
| No Python on the computer | {...} |

## 6. Limits it has to keep

{Time and size limits. What it must never do: use the network, write outside its scope, delete a file it didn't generate.}

## 7. Tests

| Statement | Test |
|---|---|
| FSD-NNN.1 | {`tests/test_name.py`, `test_empty_folder_fails`} |

## 8. Examples

{One example that shows it working, and one that shows it failing. Use made-up names.}

## 9. Open questions

- {Question. Who decides, and by when.}

## 10. Change log

| Date | Change |
|---|---|
| YYYY-MM-DD | First draft |
