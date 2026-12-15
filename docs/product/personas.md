---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-15
---

# Personas

Four people we design for. Each [use case](use-cases.md) names the persona it serves. These personas are assumptions about our users, to be checked against real issues and feedback after v0.1.0.

## P1: Maya, the repeat-process owner

- **Who:** a consultant, freelancer or small-agency owner who runs the same multi-step job every week: client outreach, client reports, video scripts, newsletters.
- **Typical moment:** Monday morning, 30 clients, a folder of half-finished drafts named `final v2` and `NEW`, and no idea who was last contacted when.
- **Skills:** comfortable with an AI agent and with folders and Markdown. Doesn't write code.
- **Environment:** one machine, one agent app, work kept in a synced folder.
- **Needs:**
  - to stop re-explaining the process every time;
  - to see and fix the intermediate drafts;
  - to know which step a job is on.
- **Done means:** she says "run this week's outreach", the agent works through it stage by stage, and she reviews every draft before anything is sent.
- **Frustrations:** long prompts that drift; losing track of which version of the rules the agent used.

## P2: Dev, the repo maintainer

- **Who:** a developer or tech lead whose repo is worked on by coding agents and by people.
- **Skills:** writes code and CI; knows git well.
- **Environment:** a git repo, CI, one or more agent tools on the team.
- **Needs:**
  - one entry file every agent tool reads;
  - folder rules that are checked in CI, not just written down;
  - no vendor lock-in.
- **Done means:** a new agent session finds the right files without hand-holding, and CI fails when someone breaks the structure.
- **Frustrations:** context files that only grow; separate instruction files per tool drifting apart.

## P3: Ana, the source-driven researcher

- **Who:** a researcher, educator or writer who turns transcripts, interviews and papers into talks, lessons or documentation.
- **Skills:** strong with sources and writing. Some scripting at most.
- **Environment:** a folder of transcripts and notes in several languages.
- **Needs:**
  - every quote traceable to its source and checked word for word;
  - ideas organised so the agent can build from them.
- **Done means:** a draft whose every quote has been checked against its source, including non-English text.
- **Frustrations:** agents inventing or slightly rewording quotes.

## P4: Sam, the contributor

- **Who:** an open-source contributor who wants to fix a bug or add a feature to folderflow itself.
- **Skills:** Python, git and GitHub.
- **Environment:** a fork of this repo.
- **Needs:**
  - a clear path from idea to merged PR;
  - written standards;
  - a quick local setup;
  - knowing which requirement a change serves.
- **Done means:** the PR passes CI and review on the first or second round, without guessing at unwritten rules.
- **Frustrations:** projects where several open PRs fix the same bug in conflicting ways because nobody wrote down the expected behaviour.
