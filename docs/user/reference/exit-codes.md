---
status: draft
type: reference
owner: "@raju-h"
last-reviewed: 2026-12-24
---

# Exit codes

When a folderflow tool stops, it gives back a number that says how it went. Your agent reads it, and so can a script.

| Code | Means | What to do |
|---|---|---|
| 0 | Everything was checked, and nothing needs attention | Nothing |
| 1 | Something needs attention, or there was nothing to check | Read what the tool printed. Each line says where the problem is and, unless it's plain, what to do about it |
| 2 | The tool was used wrongly, or it can't run here. Nothing was checked | Read the line with `error:` and start the tool again |

## Why an empty folder gives 1

If you mistype a folder's name, or pick one without any notes, a check of nothing would look like good news. So the tool says that nothing was checked, and fails:

```text
0 findings. Checked 0 files, 0 links.
photos: no Markdown files, so nothing was checked
```

If the folder is meant to be empty, add `--allow-empty`. Then the code is 0.

## What 2 usually means

| Message | What happened |
|---|---|
| `there is no folder with this name` | The name is mistyped, or the terminal is open in another folder |
| `this is a file, not a folder` | Name the folder that the file is in |
| `the following arguments are required: folder` | The name of the folder is missing |
| `unrecognized arguments` | The tool doesn't know this flag, or it was shortened. A folder name with spaces needs quotes around it |
| `folderflow needs Python 3.11 or later` | This computer's Python is too old |

## In a script

This stops with the tool's own code if a link is broken:

```bash
python3 skills/folderflow/scripts/check_links.py my-clients || exit
```

The messages can get better in any release, so a script shouldn't read them. Use the code, or the rule's name that `--json` prints. The full rules are in the [command-line conventions](../../specs/cli-conventions.md).
