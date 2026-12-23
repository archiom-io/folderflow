---
status: approved
approved-by: "@raju-h"
approved-on: 2026-12-23
owner: "@raju-h"
last-reviewed: 2026-12-23
---

# Command-line conventions

How every folderflow tool is started, what it prints and what it returns. Most people never see this: their agent runs the tools and tells them the result.

What the tools have to do is in [FSD-002](fsd/FSD-002-cli-common.md). This page is about what goes in and what comes out.

## The tools

| Tool | What it does | Its own flags | Writes |
|---|---|---|---|
| [`check_links.py`](fsd/FSD-003-check-links.md) | Checks that every link leads somewhere | `--graph FILE` | Only the file you name |
| [`build_listing.py`](fsd/FSD-004-build-listing.md) | Makes and refreshes the listings of collections | `--collection FOLDER`, `--fields A,B`, `--sort FIELD`, `--check` | `_listing.md` files |
| [`verify_quotes.py`](fsd/FSD-005-verify-quotes.md) | Checks that every quote is in its source | `--file PATH` | Nothing |
| [`check.py`](fsd/FSD-006-check.md) | Checks the workspace against folderflow's rules | None | Nothing |
| [`status.py`](fsd/FSD-007-status-and-runs.md) | Shows where every run stands | None | Nothing |
| [`new_run.py`](fsd/FSD-007-status-and-runs.md) | Makes the folder for a run, and records what goes in | A name for the run, `--flow FOLDER`, `--input PATH` | One run folder |

## Starting one

```bash
python3 skills/folderflow/scripts/check_links.py my-clients
```

On Windows, start the line with `py`. The workspace folder comes first and always has to be there: no tool guesses which folder you mean.

| Flag | What it does | Which tools |
|---|---|---|
| `--help`, `-h` | Shows how to use the tool | All |
| `--version` | Shows the version of the skill | All |
| `--json` | Prints the result [as JSON](#json) | All |
| `--allow-empty` | Finding nothing to check is fine | All except `new_run.py` |
| `--include-templates` | Checks template folders too | All except `new_run.py` |
| `--include-ignored` | Reads the files that git ignores too | All |

Flags are written in full: `--allow` doesn't stand for `--allow-empty`. A flag that a tool doesn't know is an error.

## Exit codes

| Code | Means |
|---|---|
| 0 | Everything was checked, and nothing needs attention |
| 1 | Something needs attention, or there was nothing to check |
| 2 | The tool was used wrongly, or it can't run here. Nothing was checked |

## What it prints

```text
kit/offer.md:5: `prices.md` leads to nothing: there is no kit/prices.md.
kit/voice.md:12: `rules/tone.md` leads to nothing: there is no kit/rules/tone.md.

2 findings. Checked 10 files, 13 links.
Not checked: 1 web link. The tools never use the network.
Skipped (git ignores it): media.
```

1. **Findings first**, one per line, sorted by file and line.
2. **Then one line that counts** the findings and what was checked.
3. **Then what wasn't checked, and why.** After ten names it only counts.

All of this goes to standard output. Only two things go to standard error: a message about wrong use, and the line that says nothing was checked. A message about wrong use starts with the tool's name, as in `check_links.py: error: notes.md: this is a file, not a folder`. The specs show only the part after `error:`.

The text is always UTF-8.

## A finding

```text
path:line: what's wrong. What to do about it.
```

- **The path** starts at the top of the workspace and has forward slashes, on every system.
- **The line** is left out if the finding is about the whole file.
- **The words** come from the [glossary](../product/glossary.md), because the reader may never have written code.
- **What to do** is left out only if it's plain from the rest.

Messages can get better in any release. Scripts shouldn't read them: use the rule's name in the JSON instead.

## JSON

With `--json`, standard output holds one object and nothing else:

```json
{
  "tool": "check",
  "format": 1,
  "ok": false,
  "checked": {"files": 9, "stages": 3, "runs": 0},
  "findings": [
    {
      "rule": "brief",
      "path": "flow/02-draft/BRIEF.md",
      "line": null,
      "message": "nothing says what this stage writes. Add a \"Writes\" section with a list."
    }
  ],
  "skipped": [{"path": "kit/host.md", "reason": "a shortcut"}],
  "notices": []
}
```

| Field | Holds |
|---|---|
| `tool`, `format` | Which tool wrote it, and the version of this format |
| `ok` | `true` if the exit code is 0 |
| `checked` | What was looked at, and how many |
| `findings` | Every finding. `line` is `null` if it's about the whole file |
| `skipped` | What was left out, and why |
| `notices` | Anything else worth knowing, such as "git isn't installed" |

Every rule has a name that stays the same when its message changes:

| Tool | Its rules |
|---|---|
| All | `read` for a file that can't be read, `header` for a broken header |
| `check_links.py` | `link`, and `path` for a brief that reads what won't be there |
| `build_listing.py` | `listing` |
| `verify_quotes.py` | `quote` |
| `check.py` | The nine in [FSD-006](fsd/FSD-006-check.md#2-behaviour) |
| `status.py` | `verdict` and `run` |

A tool may add fields of its own, such as `runs` in `status.py`. We can add a field in any release. Removing or renaming one raises `format`, and counts as a breaking change in [our version numbers](../engineering/versioning-and-release.md).

## What gets skipped

| Skipped | Why | To include it |
|---|---|---|
| Files that git ignores, inside a git repository | They're temporary, or private on purpose | `--include-ignored` |
| Folders called `templates` or `presets` | Links in a template only work once it's copied | `--include-templates` |
| Shortcuts (symbolic links, and junctions on Windows) | They can lead outside the workspace | Can't be included |
| A folder with a git repository of its own | It's another project | Start the tool on that folder |
| `.git` | It belongs to git | Can't be included. It's the only thing skipped without a word |

## Files a tool writes

- **It never overwrites or deletes a file that it didn't make** (R4.03).
- **It says which file it wrote.**
- **A file is whole or it isn't there.** Nobody ever finds half of one.
- **They're the same on every system:** UTF-8, with the same line ends.
