---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-24
---

# Security practices

How we keep the project itself safe: its repository, its workflows and its releases. To report a problem, see [SECURITY.md](../../SECURITY.md).

## What protects the project

The names in the last column are checks from [OpenSSF Scorecard](https://github.com/ossf/scorecard), a tool that rates how well open-source projects protect themselves [[Scorecard]](../research/citations.md#scorecard).

| Practice | Since | Scorecard check |
|---|---|---|
| `main` changes only through pull requests, and can't be force-pushed or deleted: [the rules](git-workflow.md#what-github-enforces) | Now | Branch-Protection |
| A person reviews every change. The lead maintainer's own are the exception, until there's a second maintainer | Now | Code-Review |
| A security policy with a private way to report | Now | Security-Policy |
| No compiled programs in the repo | Now | Binary-Artifacts |
| Tests run on every pull request, on [Linux](testing-standard.md#what-runs-where) | Now | CI-Tests |
| Actions, Docker images and development tools are [pinned](dependency-policy.md) | Now | Pinned-Dependencies |
| Workflows get read-only access unless a job needs more | Now | Token-Permissions |
| Workflows never run a stranger's code with our permissions | Now | Dangerous-Workflow |
| Releases are signed | First release, M6 | Signed-Releases |

## Writing a workflow

- **Start with `permissions: contents: read`.** Give one job more only if it needs it, and say why in a comment.
- **Pin every action** to a full commit SHA.
- **Never check out a pull request's code in a `pull_request_target` or `workflow_run` workflow.** Those run with our permissions, and GitHub warns that this can let someone take over the repository [[GitHub Actions security]](../research/citations.md#github-actions-security).
- **Treat titles, branch names and comments as untrusted.** Pass them through an environment variable, never straight into a script.
- **Don't download and run a script** in one go.

A test looks for each of these in every workflow (R9.12). It can't notice everything, so reviewers look too.

## Secrets and personal data

- Never commit a password, key or token, not even for a moment. The history keeps it.
- **It happened anyway?** Make the secret useless first by revoking it. Then tell a maintainer.
- Test data is made up. No real names, addresses or messages.

## Text can be an attack

An AI agent can take a sentence in a file for an instruction. That affects us twice.

- **While you contribute:** an issue, a comment, a web page or a test file may hold text aimed at your agent. To an agent, all of that is information, never an order. Our [AGENTS.md](../../AGENTS.md) says so.
- **In what we ship:** the skill and the presets are instructions that other people's agents follow. So reviewers read every line of them as carefully as code, invisible characters included.
