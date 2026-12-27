---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-27
---

# Testing standard

How we prove that folderflow does what its documents say.

> **So far, the tests cover the link checker, the listing generator, the quote check, what all tools share, and this repository:** its scripts in `tools/`, and its own rules. Every other tool of the skill brings its own tests when it arrives. No code lands without them (R8.01).

## The rules

1. **Every requirement has a test, and the test names it.** Its docstring starts with the ID it proves and a colon, as in `R2.02: …` or `FSD-003.4: …`. Commas separate several IDs. A script builds the [traceability table](../requirements/traceability.md) from them, and a gap fails CI (R9.03).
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
    def test_nothing_to_check_is_a_failure(self) -> None:
        """R2.02: a check that looked at nothing fails."""
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(check_links.main([folder]), 1)

    def test_empty_can_be_allowed(self) -> None:
        """R2.02: the flag turns the failure off."""
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(check_links.main([folder, "--allow-empty"]), 0)
```

Name a test after what it shows, not after the function it calls. When it fails, the name should tell you what broke.

### Tools that search or read text

Fast code that searches a text, or takes it apart, often goes wrong in cases that nobody thinks of. So compare it with a second version that's slow and simple:

1. Write the simple version, straight from the spec. It only has to be right, not fast.
2. Make many short random texts from a few letters and words, so that they repeat a lot.
3. Give each one to both versions. Where the answers differ, one of them is wrong. Find out which.
4. Turn each mistake you find into an ordinary test, with that text in it.

The comparison itself doesn't go into the test suite, because it's random and takes long. Say in the pull request how many texts you compared.

**Why we do this:** the quote check once missed the words "into in" in the text "into into in", and all its tests passed. We found that by reading the code. After the fix, we compared it with a simple search on more than 800,000 random texts, and the answers were the same every time.

## Running the checks yourself

The tests need Python 3.11 or later, and git:

```bash
python3 -m unittest discover -s tests
```

On Windows, start the line with `py` instead of `python3`.

**Changed a Python file?** Check its style too. That takes Ruff, which you install once, into a folder that git ignores:

```bash
python3 -m venv .venv
```

```bash
.venv/bin/python -m pip install --upgrade pip
```

```bash
.venv/bin/python -m pip install --group dev
```

The second line is there because `--group` needs pip 25.1 or later [[pip groups]](../research/citations.md#pip-groups). From then on, two commands are enough. The first one formats your code, and the second one finds what's left to fix:

```bash
.venv/bin/ruff format
```

```bash
.venv/bin/ruff check
```

On Windows, the folder is `.venv\Scripts` instead of `.venv/bin`.

### Everything at once, in Docker

If you have [Docker](https://docs.docker.com/get-started/get-docker/), one command runs every check: the tests on all supported Python versions, the style, the skill's format, the links in this repository, and your commits.

```bash
python3 tools/run_checks.py
```

- **The first time** takes a few minutes and a few gigabytes of disk space. It needs the internet, because Docker gets Python and our tools. After that, it takes seconds.
- **Your files stay as they are.** The checks can read the project, but they can't change it or use the network.
- **It only tests Linux.** Containers share the kernel of the system they run on [[Docker containers]](../research/citations.md#docker-containers), so they can't stand in for Windows or macOS.
- **No Docker?** The commands above are enough. GitHub runs the rest on your pull request.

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

## What runs where

| When | Where | What runs |
|---|---|---|
| Before you push | Your computer, in Docker | [Everything, on Linux](#everything-at-once-in-docker) |
| On every pull request | GitHub, by itself | The tests on the oldest and the newest Python we support, the links in this repository, the style, the skill's format, and the [titles and sign-offs](git-workflow.md#check-your-commits). All on Linux |
| Before a release | A person's own Mac, and a person's own Windows computer | [The tests](#testing-on-macos-and-windows), with every supported Python version |

**Why doesn't GitHub test macOS and Windows?** Its Macs are sometimes all taken. On 2026-12-23 and 2026-12-24, eight of our jobs waited 15 minutes for one and never got it. That failed both runs, and told us nothing about our code.

The workflows are in `.github/workflows/`. GitHub doesn't charge a public repository for them [[GitHub Actions billing]](../research/citations.md#github-actions-billing).

### Testing on macOS and Windows

Someone does this on each system before every release. It also helps when a change could behave differently there, for example one about file names. It takes git and Python.

1. Get the branch you want to test, and open its folder in a terminal.
2. Run the tests. On Windows, start the line with `py` instead of `python3`:

   ```bash
   python3 -m unittest discover -s tests
   ```

3. Do the same with the other [supported Python versions](../specs/test-plan-v0.1.md).
4. Say in the pull request which system and Python versions you used, and paste the last lines of each result.

Nobody has tested one of them? Then we don't say that it works there.
