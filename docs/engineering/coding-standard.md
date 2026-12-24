---
status: approved
approved-by: "@raju-h"
approved-on: 2026-12-24
owner: "@raju-h"
last-reviewed: 2026-12-24
---

# Coding standard

How we write Python for folderflow: the tools that come with the skill, the scripts that look after this repository, and the tests.

> **The code has only just started.** So far there are the scripts in `tools/` that look after this repository, and the tests. The skill's own tools come with the alpha and the beta (M4 and M5 in the [roadmap](../product/roadmap.md)).

## What every tool promises

These come before style. Each one is a requirement, so a change that breaks one is a bug.

| A tool | Source |
|---|---|
| uses only the Python standard library, and runs on Python 3.11 and later | R2.03 |
| makes no network request | [PRD § 7](../product/prd.md#7-non-functional-requirements) |
| stays inside the workspace folder, and reports whatever it skipped | R2.08 |
| never deletes or overwrites a file it didn't generate | R4.03 |
| fails when it can't do its check, or found nothing to check | R2.01, R2.02 |
| handles any language and any file name | R2.06 |

The IDs are explained in [requirements](../requirements/requirements.md).

## Style

- **Formatting isn't up for discussion.** [Ruff](https://docs.astral.sh/ruff/) formats and checks the code. Its settings are in [`pyproject.toml`](../../pyproject.toml).
- **PEP 8, with lines up to 99 characters.** Comments and docstrings stay within 72, which is PEP 8's own condition for longer lines [[PEP 8]](../research/citations.md#pep-8).
- **Names say what things are**, in whole words: `stale_listings`, not `sl` or `data2`. Functions start with a verb.
- **Type hints** on every function, its result included.
- **Docstrings** on every module, and on every function that another file uses. They follow PEP 257: one line that says what the function does or returns, then details only if someone needs them [[PEP 257]](../research/citations.md#pep-257).
- **Comments say why.** The code already says what.
- **No leftovers.** No commented-out code, and no "fix this later" notes. Open an issue instead.

## The shape of a tool

1. **One job, one file.** What the tools share lives in one shared module.
2. **Functions do the work and return the result.** Only `main` reads arguments and prints, which makes everything else easy to test.
3. **`main(argv=None)` returns the exit code**, and the file ends by passing it to `sys.exit`.
4. **`argparse` reads the arguments.** It already stops with exit code 2 when they're wrong [[argparse]](../research/citations.md#argparse).

| Exit code | Means |
|---|---|
| 0 | Everything was checked, and it's fine |
| 1 | Something needs attention, or there was nothing to check |
| 2 | The tool was used wrongly, for example with an unknown flag or a missing folder |

The [command-line conventions](../specs/cli-conventions.md) settle the details. If they disagree with this page, they win.

## Fail closed, in code

```python
# No: an empty folder passes.
findings = [f for path in files for f in check(path)]
return 1 if findings else 0
```

```python
# Yes: having nothing to check is a failure.
if not files and not args.allow_empty:
    print(f"{args.root}: no Markdown files, so nothing was checked", file=sys.stderr)
    return 1
findings = [f for path in files for f in check(path)]
return 1 if findings else 0
```

## Files and text

- **Use `pathlib`** for paths. Print them relative to the workspace and with forward slashes, so the output is the same on every system.
- **Always pass `encoding="utf-8"`.** Before Python 3.15 the default depends on the computer [[PEP 686]](../research/citations.md#pep-686).
- **Write text with `newline="\n"`**, so a file generated on Windows matches one generated on a Mac.
- **Never leave half a file.** Write to a temporary file in the same folder, then swap it in with `os.replace`.
- **Sort lists of files.** Each system returns them in its own order.
- **Expect any name:** spaces, any script, or two names that differ only in upper and lower case.

## Messages

A message says where the problem is, what's wrong and what to do about it.

```text
No:   Error: invalid brief
Yes:  flow/02-draft/BRIEF.md: nothing says what this stage writes. Add a "Writes" section.
```

- Results go to standard output, and errors about how the tool was used go to standard error.
- A person's mistake never ends in a Python traceback.
- Use the [glossary's](../product/glossary.md) words. The reader may never have written code.

## Never

- Use `eval`, `exec` or `pickle` on anything from a workspace.
- Use `shell=True`, or run a program that a workspace names.
- Catch every exception and carry on. That hides a check that didn't run.
- Write a file without saying so.

## What checks what

| Rule | Checked by |
|---|---|
| Formatting, line length, type hints, docstrings, unsafe calls | Ruff, in CI |
| What every tool promises | Tests, with a passing and a failing case for each: see the [testing standard](testing-standard.md) |
| Clear names, useful messages, comments that say why | Reviewers. No script can judge these well |

Think a rule is wrong? Open an issue. Changes to this page need the lead maintainer's approval.
