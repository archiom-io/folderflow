---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-23
---

# Personas

Five people we design for. Each [use case](use-cases.md) names the persona it serves. These personas are assumptions about our users, to be checked against real issues and feedback after v0.1.0.

**Maya, Ana and Kai never open a terminal.** Everything they do has to work without git, Python or code (R10.05, R10.09). Dev and Sam do write code.

## P1: Maya, the repeat-process owner

- **Who:** a consultant, freelancer or small-agency owner who finds her own clients and runs the same multi-step jobs every week: outreach, client reports, newsletters.
- **Typical moment:** Monday morning, 30 clients, a folder of half-finished drafts named `final v2` and `NEW`, and no idea who was last contacted when.
- **Skills:** comfortable with an AI agent and with folders. Doesn't write code.
- **Environment:** one machine, one agent app, work kept in a synced folder.
- **Needs:**
  - to stop re-explaining the process every time;
  - to know who to contact next, and why;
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

- **Who:** a researcher, student, educator or writer who turns papers, interviews and transcripts into reviews, talks, lessons or documentation.
- **Skills:** strong with sources and writing. Not expected to write code.
- **Environment:** a folder of papers, transcripts and notes in several languages.
- **Needs:**
  - every quote traceable to its source and checked word for word;
  - a record of which sources were left out, and why;
  - ideas organised so the agent can build from them.
- **Done means:** a draft whose every quote has been checked against its source, including non-English text.
- **Frustrations:** agents inventing or slightly rewording quotes.

## P4: Sam, the contributor

- **Who:** an open-source contributor who wants to fix a bug or add a feature to folderflow itself.
- **Skills:** Python, git and GitHub.
- **Environment:** a fork of this repo, often with an AI coding agent open next to it.
- **Needs:**
  - a clear path from idea to merged PR;
  - written standards;
  - a quick local setup;
  - project rules that the agent picks up by itself;
  - knowing which requirement a change serves.
- **Done means:** the PR passes CI and review on the first or second round, without guessing at unwritten rules.
- **Frustrations:** projects where several open PRs fix the same bug in conflicting ways because nobody wrote down the expected behaviour.

## P5: Kai, the video creator

- **Who:** a video editor or YouTuber who plans, edits and publishes videos regularly, alone or for clients.
- **Typical moment:** three hours of footage, a script in a chat window, captions in a notes app, and no title yet.
- **Skills:** expert in an editing app and comfortable with an AI app. Doesn't write code.
- **Environment:** one computer or external drive with large footage folders, and editing projects that depend on them.
- **Needs:**
  - the planning and writing around each video done the same way every time;
  - to know what's in each clip without watching everything again;
  - footage and editing projects left exactly where they are.
- **Done means:** Kai says "plan and prep this week's video", gets a script, clip notes, an edit plan and publishing text to approve, and not one footage file has moved.
- **Frustrations:** tidying a folder, then opening the editing project to find its files missing.

## Who the other presets are for

The other eighteen [planned presets](prd.md#presets) serve people close to the personas above. This is our judgement, and nobody from these fields has confirmed it yet. If a group turns out to need something different, it gets its own persona.

| Preset | Closest to | What's different |
|---|---|---|
| `podcast` | Kai | Audio instead of video. Quotes in show notes are checked against the transcript |
| `writing` | Ana | Interviews and articles instead of papers. Exact quotes only |
| `teaching` | Ana | Goals, lessons and materials, reviewed after teaching. It never grades students |
| `translation` | Maya | Client work in steps. A person does the revision |
| `family-history` | Ana | Proof for every claim about a person. Living relatives' details stay private |
| `job-search` | Maya | One note per application instead of one per client |
| `photography` | Kai | Photos instead of footage, one run per shoot. Photos and the editing app's own files never move |
| `music` | Kai | Songs instead of videos. Audio and session files never move |
| `design` | Maya | A project with an end, instead of a weekly job |
| `marketing` | Maya | One campaign for many people, instead of one message per client |
| `events` | Maya | Everything leads up to one date. The guest list stays private |
| `grants` | Ana | Deadlines and funders' rules on top of the writing. A person submits |
| `data-analysis` | Ana | Tables instead of texts. Every number points to where it came from |
| `records` | Maya | Receipts and invoices. A person checks the totals |
| `support-answers` | Maya | One note per question. Customers' names are left out |
| `real-estate` | Maya | One note per sale, with the papers it still needs. It never screens buyers or tenants |
| `document-review` | Ana | Contracts and case files instead of papers. A lawyer checks everything |
| `household` | Maya | Papers at home instead of clients. It never stores account numbers, ID numbers or passwords |
