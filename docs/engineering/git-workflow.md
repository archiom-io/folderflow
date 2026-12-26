---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-24
---

# Git workflow

How a change gets from your computer into `main`: the words we use, the branch rules, the commit format, the sign-off and the pull request.

First time? [Your first contribution](../contributing/first-contribution.md) has the exact steps and commands.

## The words

| Term | What it means here |
|---|---|
| **Repository**, repo | The project's folder, with its whole history |
| **`main`** | The only permanent branch. It holds the latest approved state, and every release comes from it |
| **Branch** | A separate line of work that starts from `main`. Ours live for one change and are then deleted |
| **Fork** | Your own copy of the repo on GitHub. You need one unless you're a maintainer |
| **Commit** | One saved step, with a title that says what it does |
| **Sign-off** | The line in a commit that certifies you may submit it |
| **Pull request**, PR | Your request to merge a branch. The review happens there |
| **Draft pull request** | A pull request that isn't ready for review yet |
| **Base** and **compare** | On GitHub's pull request page: the branch you're merging into (`main`), and the branch with your change |
| **Squash merge** | All commits of a pull request become one commit on `main` |
| **Tag** | A permanent name for one commit. Every release is a tag, such as `v0.1.0` |
| **Ruleset** | The rules GitHub enforces on a branch. Ours protects `main` |

## Branch rules

1. **`main` is the only permanent branch.** There's no `develop`, and no release branch that stays. Releases are tags.
2. **Nobody works on `main` directly.** Every change goes through a pull request, the maintainers' own included.
3. **One branch, one change.** If one title can't describe it, split it.
4. **Start from the latest `main`, and keep it short:** days, not weeks. DORA's research links better software delivery to few active branches and frequent merges [[DORA]](../research/citations.md#dora).
5. **Once review has started, add commits** instead of rewriting old ones, so reviewers can see what's new. It all becomes one commit in the end. Adding a missing sign-off is the exception.
6. **Delete it after the merge.** GitHub does that for branches in this repo. In a fork, you do.

### Branch names

`<type>/<what>`, in lowercase letters, digits and hyphens. Dots are for version numbers only. If there's an issue, put its number first.

| Type | For | Example |
|---|---|---|
| `feat/` | Something new for users | `feat/issue-12-podcast-preset` |
| `fix/` | Something broken | `fix/issue-34-links-in-headings` |
| `docs/` | Documents only | `docs/backup-step` |
| `chore/` | Everything else, such as tests, workflows and clean-up | `chore/pin-actions` |
| `release/` | Preparing a release (maintainers) | `release/v0.1.0` |

The pattern follows [Conventional Branch](https://conventionalbranch.org/) [[source]](../research/citations.md#conventional-branch). Only `docs/` is our own addition. Names that AI tools pick by themselves, such as `claude/…`, `codex/…`, `copilot/…` or `cursor/…`, are fine as they are.

**A branch name never blocks your pull request.** It's gone after the merge. The title is what stays.

## Commits

```text
<type>: <what the change does>

docs: explain the backup step
fix(check-links): find links inside headings
feat!: rename the verdict file
```

| Type | Use it for |
|---|---|
| `feat` | Something new for users |
| `fix` | A bug fix |
| `docs` | Documents only |
| `test` | Tests only |
| `refactor` | Code that changes without behaving differently |
| `ci` | Workflows and automation |
| `chore` | Anything that fits nowhere else |
| `revert` | Undoing an earlier change |

- **Write the title as an instruction:** "add", not "added". Keep it under 72 characters, in lowercase, with no full stop.
- **Name the part you changed in brackets** if it helps, such as a tool or a preset.
- **Say why** below the title when the title doesn't make it obvious.
- **Breaking change?** Put `!` before the colon, and end the message with `BREAKING CHANGE: ` and what people have to do.

This is [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/) with a fixed list of types [[source]](../research/citations.md#conventional-commits).

## Sign-off

Every commit ends with a line like this:

```text
Signed-off-by: Sam Rivera <sam@example.com>
```

It certifies the [Developer Certificate of Origin](https://developercertificate.org/): you made the change, or you have the right to submit it under our license. The certificate also says that the record is public and kept indefinitely, with your name and email in it [[DCO]](../research/citations.md#dco).

| Where you are | How to sign off |
|---|---|
| Committing with git | `git commit -s` |
| Commits already made on your branch | `git rebase --signoff main` |
| Editing on GitHub's website | Type the line yourself at the end of the description. If the form says "Sign off and commit changes", GitHub adds it for you |

- **Only a person signs off.** An AI agent can't certify anything, so it never adds this line: see [contributing with an AI agent](../contributing/ai-agents.md).
- **Prefer to keep your email private?** Use the `noreply` address GitHub gives you [[GitHub noreply]](../research/citations.md#github-noreply).

### Check your commits

A script reads every commit on your branch, and says what's wrong with a title or a sign-off:

```bash
python3 tools/check_commits.py
```

On Windows, start the line with `py` instead of `python3`. The same check runs on every pull request when commits arrive, and looks at its title too. If you change only the title, it doesn't start again, so a maintainer reads the title before merging.

## Pull requests

- **Keep it small.** A reviewer should be able to read it in one sitting.
- **Use the commit format for the title too.** When a pull request has several commits, GitHub names the merged commit after the pull request. When it has one, GitHub uses that commit's title [[GitHub merges]](../research/citations.md#github-merges).
- **Link the issue** with `Closes #12`, and GitHub closes it on merge.
- **Want early feedback?** Open it as a draft.
- **A maintainer merges it**, after one approval. What reviewers look for: [code review](code-review.md).

## What GitHub enforces

| Rule on `main` | Enforced by GitHub |
|---|---|
| Changes only through a pull request | Yes |
| One approval before merging | Yes |
| Squash merge only | Yes |
| No force-push and no deletion | Yes |
| Merged branches are deleted | Yes, for branches in this repo |
| Tests, style, commit titles and sign-offs pass | Yes, without exceptions |

Anyone can [read the active rules](https://github.com/archiom-io/folderflow/rules) [[GitHub rulesets]](../research/citations.md#github-rulesets).

**One exception, in the open.** GitHub doesn't let authors approve their own pull requests [[GitHub approvals]](../research/citations.md#github-approvals), and we have one maintainer so far. So the lead maintainer may merge their own pull request without an approval. They still can't push to `main` directly. We'll look at this again when a second maintainer joins.
