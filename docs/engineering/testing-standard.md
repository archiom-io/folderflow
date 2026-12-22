---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-23
---

# Testing standard

How we prove that folderflow does what its documents say.

> **There are no tests yet.** They arrive with the first code, before the alpha (M4 in the [roadmap](../product/roadmap.md)). From then on, no code lands without them (R8.01).

## The rules

1. **Every requirement has a test, and the test names it.** Its docstring starts with the ID it proves, such as `R2.02` or `FSD-003.4`. A script builds the [traceability table](../requirements/traceability.md) from those IDs, and a gap fails CI (R9.03).
2. **Every check gets at least two tests:** one input that passes and one that fails. A check nobody has seen fail hasn't been tested.
3. **A bug fix starts with a test that fails.** It goes into the same pull request as the fix.
4. **Use real files.** Tests build a small workspace in a temporary folder and run the tool on it.
5. **Same result every time.** No network, no dependence on today's date, the test order or the computer's language.
6. **Fast.** The whole suite should finish within a minute on an ordinary laptop, so that people run it.

## What every tool is tested with

| Input | Expected |
|---|---|
| A folder that doesn't exist, a file instead of a folder, an unknown flag, a flag without its value | Exit code 2 and a message that helps |
| An empty folder | Exit code 1, unless empty was allowed |
| File names with spaces and non-Latin characters | Works |
| Chinese, Spanish and German text | Works, quotes included |
| A shortcut that leads outside the workspace | Not followed, and reported |
| Two names that differ only in upper and lower case | Handled the same way on every system |
| A workspace inside a git repository, and one outside | Files that git ignores are skipped only inside one |

## Writing a test

We use `unittest`, which comes with Python, so there's nothing to install.

```python
class EmptyFolder(unittest.TestCase):
    def test_nothing_to_check_is_a_failure(self):
        """R2.02: a check that looked at nothing fails."""
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(check_links.main([folder]), 1)

    def test_empty_can_be_allowed(self):
        """R2.02: the flag turns the failure off."""
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(check_links.main([folder, "--allow-empty"]), 0)
```

Name a test after what it shows, not after the function it calls. When it fails, the name should tell you what broke.

To run them all:

```bash
python3 -m unittest discover -s tests
```

On Windows, start the line with `py` instead of `python3`.

## Where things go

| Path | Holds |
|---|---|
| `tests/test_<tool>.py` | The tests of one tool |
| `tests/fixtures/<topic>/` | Small example folders that several tests share |
| `tests/helpers.py` | What several test files need |

**Fixtures** are small, written for this project, and free of real people's data. The README in that folder says what each one is for.

## What a script can't test

Whether an agent understands a workspace takes a real agent, and whether a page is clear takes a real reader. People check these before a release:

- the cold-start test, with and without Python (SM-08, SM-14);
- installing the skill in each agent we call tested (SM-13);
- a person from the field trying a preset (SM-16).

They're defined in [success metrics](../product/success-metrics.md).

## In CI

Every pull request runs the whole suite on Linux, macOS and Windows, and on every supported Python version. It has to pass before the merge.
