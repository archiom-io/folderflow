---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-24
---

# Dependency policy

What folderflow may rely on, and how to propose something new.

Every dependency is code we didn't write, and it can break, disappear or turn harmful. So we take very few.

## The rules

| Where | Rule |
|---|---|
| **The skill and its tools** | The Python standard library only (R2.03). No exceptions: people should never have to install a package to use folderflow |
| **Anything we generate**, such as the viewer | Nothing loaded from the internet (R7.01) |
| **Development and CI** | Few tools, each pinned to an exact version |
| **Docker images** | Pinned to an exact version and its fingerprint (`sha256:…`), and only for our checks |
| **GitHub Actions** | Pinned to a full commit SHA, with the version in a comment (R9.12) |

GitHub recommends pinning an action to its full commit SHA, because a tag can later point to different code [[GitHub Actions security]](../research/citations.md#github-actions-security).

We use two development tools. [Ruff](https://docs.astral.sh/ruff/) formats and checks the code, and the Agent Skills validator checks the skill (R8.02). [`pyproject.toml`](../../pyproject.toml) has the exact versions. [Docker](../../tools/checks.Dockerfile) is optional: it runs all checks on your own computer, in the official Python images.

The validator comes from the people who wrote the Agent Skills format, at one exact commit. We don't install the package with its name from PyPI, because someone else published that one [[Agent Skills validator]](../research/citations.md#agent-skills-validator).

## Proposing a development tool

Open an issue with the feature form, and answer these:

1. What does it do for us that a short script couldn't?
2. Who maintains it, and when was its last release?
3. What does it bring along?
4. Which license does it have?
5. What would we do if it disappeared?

A maintainer decides. If the choice is hard to undo, it also gets a decision record.

## Updating one

The validator's commit is in two files, `ci.yml` and `checks.Dockerfile`, and a test keeps them the same.

One tool per pull request. Read its release notes, and say in the pull request what changes for us.

## Copying code, text or data from elsewhere

Writing it yourself is almost always better. If you do bring something in:

- **Its license has to allow it.** The licenses the Apache Software Foundation lists as Category A, such as MIT, BSD and Apache-2.0, fit ours [[ASF licenses]](../research/citations.md#asf-licenses).
- **Say so in the pull request**, with a link to the original.
- **Keep its copyright notice**, and give credit where the license asks for it.

No license on the original? Then you can't use it: without one, the author keeps all rights. The same goes for text an AI agent repeats from somewhere else.
