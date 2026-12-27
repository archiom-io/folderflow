# Contributing to folderflow

Thank you for helping. You don't need to write code: a clearer sentence, a bug report or an idea for a preset all count.

> **Where things stand.** folderflow is an alpha, and hardly anyone has tried the skill. The most useful help right now is [installing the test version](docs/user/how-to/install.md) and trying it on a copy of a folder, fixing docs, proposing presets and questioning the plan. What comes next is in the [roadmap](docs/product/roadmap.md).

By taking part you agree to the [code of conduct](CODE_OF_CONDUCT.md).

## Where to start

| You want to | Do this |
|---|---|
| Fix a typo or an unclear sentence | Open a pull request straight away |
| Report something that doesn't work | [Open an issue](https://github.com/archiom-io/folderflow/issues/new/choose) with the bug form |
| Suggest a feature, or a preset for your kind of work | [Open an issue](https://github.com/archiom-io/folderflow/issues/new/choose) first, so you don't build something we can't merge |
| Ask a question | See [SUPPORT.md](SUPPORT.md) |
| Report a security problem | Privately, please: see [SECURITY.md](SECURITY.md) |

New to GitHub? [Your first contribution](docs/contributing/first-contribution.md) goes through every click, with or without git.

## How a change moves

1. **Issue.** It says what's wrong or missing. Small fixes can skip this step.
2. **Branch.** You make the change on your own branch, usually in a fork.
3. **Sign-off.** You certify that you may submit it: `git commit -s`.
4. **Pull request.** You fill in the template, which asks what you changed and how you checked it.
5. **Review.** Automatic checks run, and a maintainer reads it. They may ask for changes.
6. **Merge.** Your pull request becomes one commit on `main`.

A new feature takes a longer path, from idea to requirement, spec and release: see the [feature lifecycle](docs/contributing/feature-lifecycle.md).

## Four things every change needs

- **A title in our format**, such as `docs: explain the backup step`. See [git workflow](docs/engineering/git-workflow.md#commits).
- **Your sign-off on every commit.** It certifies the [Developer Certificate of Origin](https://developercertificate.org/). The name and email in it stay public for good.
- **Original work.** Send only what you wrote, or what its license lets you share here, with credit. Under section 5 of the [license](LICENSE), what you submit is covered by Apache-2.0.
- **A person who has read it.** That's you, even if an AI agent wrote it.

## Working with an AI agent

Go ahead. Most coding agents read [AGENTS.md](AGENTS.md) by themselves, so they already know our rules. You stay responsible: you read the change, you sign it off, and you say which tools helped. The agent never posts without your OK. The full rules, and what each tool needs, are in [contributing with an AI agent](docs/contributing/ai-agents.md).

## Standards

| Standard | Read it when you |
|---|---|
| [Git workflow](docs/engineering/git-workflow.md) | create a branch, commit or open a pull request |
| [Docs standard](docs/engineering/docs-standard.md) | write or change any document |
| [Coding standard](docs/engineering/coding-standard.md) | write Python |
| [Testing standard](docs/engineering/testing-standard.md) | add or fix a behaviour |
| [Definition of done](docs/engineering/definition-of-done.md) | think you're finished |
| [Code review](docs/engineering/code-review.md) | review, or wonder what reviewers look for |
| [Versioning and release](docs/engineering/versioning-and-release.md) | change something users will notice |
| [Dependency policy](docs/engineering/dependency-policy.md) | want to add a package or a workflow action |
| [Security practices](docs/engineering/security-practices.md) | touch workflows, permissions or file handling |

## What to expect

One maintainer looks at issues and pull requests about once a week, so a first reply can take a week or more. If you've heard nothing after two weeks, leave a comment. We may ask for changes, and we may say no. When we do, we say why.

Who decides what, and how to become a maintainer: [GOVERNANCE.md](GOVERNANCE.md).
