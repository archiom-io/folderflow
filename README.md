# folderflow

**Stop re-explaining your work to AI. Write it down once as folders, and any agent can run it, step by step, while you stay in charge.**

For people who make videos, find clients, do research, or just have a folder that got out of hand. Developers too. No code needed.

> **Status: alpha.** There's a [test version](#install) for people who want to help us find mistakes. Few people have tried it, and things may change until 1.0.0. What comes when: [roadmap](docs/product/roadmap.md).

folderflow is an [Agent Skill](https://agentskills.io/specification) plus a few small tools. It turns a messy folder, or a process that lives in your head, into numbered stages with a short brief and a check at each one. Then you open the folder in your AI agent and say what you want done.

## Pick your kind of work

A **preset** is a ready-made workspace for one kind of work. Your agent copies it, asks a few questions and fits it to you.

| You | You'll say | You'll get |
|---|---|---|
| **Make videos** | "Plan and prep this week's video" | A script, notes on every clip, an edit plan, titles and captions. Your footage never moves |
| **Find clients** | "Who should I contact this week? Draft it" | One note per lead and a personal draft for each. You approve, you send |
| **Do research** | "Turn these papers into a review I can defend" | Every claim traced to its source, and every quote checked word for word |

Those three come first, in v0.1.0. Eighteen more are planned:

- **v0.2.0:** podcasts, writing and journalism, teaching, translation, family history, job hunting
- **v0.3.0:** photography, music, design, marketing, events, grants
- **v0.4.0:** data analysis, small-business records, customer support, real estate, legal document review, household papers

**Do you do one of these jobs?** [Tell us how you work](https://github.com/archiom-io/folderflow/issues/3), and you could be the first to try it.

**Not on the list?** Describe how you work and your agent will build the folder with you. Or [tell us what's missing](https://github.com/archiom-io/folderflow/issues/1).

## Before and after

```text
Before                              After
client-stuff/                       client-outreach/
├── notes final v2.docx             ├── AGENTS.md          ← where to start, what goes where
├── Copy of leads (1).xlsx          ├── clients/           ← one note per lead, with its stage
├── email draft OLD.txt             │   ├── acme.md
├── email draft NEW.txt             │   └── globex.md
├── acme stuff/                     ├── kit/               ← your voice, offer, rules
└── random/                         │   └── voice.md
                                    ├── flow/              ← the weekly steps
                                    │   ├── 01-find/
                                    │   ├── 02-qualify/    ← you decide who fits
                                    │   ├── 03-draft/
                                    │   ├── 04-review/     ← you approve before anything goes out
                                    │   └── 05-follow-up/
                                    └── runs/              ← a record of every week
```

## More you'll be able to do

- **Clean up a messy folder.** The agent waits until you have a backup, shows you every move, then reorganises without losing a file. Footage, photos and other apps' project files stay where they are.
- **Run the same report every week.** The steps stay the same, and you can see and fix every draft.
- **Turn one recording into five posts.** A blog post, a newsletter and social posts, with every quote checked against the transcript.
- **Give coding agents a repo they understand.** One entry file every agent reads, with folder rules checked in CI.

## No code needed

- **One ZIP to upload.** No terminal, no git, no installer.
- **Works without Python.** Some checks are small Python scripts. Where they can't run, the agent checks by hand if it can, and tells you what it couldn't check. It never says a check passed when it didn't run.
- **You'll know what to say.** Set-up ends with the exact sentence to use next time.

## Works with your agent

Built for any agent that supports [Agent Skills](https://agentskills.io/), such as Claude, Claude Code, ChatGPT & Codex, Grok Build (formerly Cursor), OpenCode, Google Antigravity, Hermes Agent and OpenClaw ([see more](https://agentskills.io/clients)).

Two things to check in your app: that your plan includes skills, and that it can open a folder on your computer. Our [notes on each app](docs/research/citations.md#agent-apps-and-platforms) link to the official help pages.

We'll mark each agent **tested** once its install has been checked end to end. Until then, support means the agent reads Agent Skills, not that we've tested it.

## Why it's different

- **You can see everything.** Every step's output is a plain file you can open, edit and rerun.
- **You stay in charge.** Every stage ends at a check. folderflow drafts; it never sends, posts or pays.
- **Checked by tools, not promises.** If a script can check a rule, a script does. A check that found nothing to look at counts as a failure.
- **A trail for every run.** What went in, what came out and what was approved, kept in its own folder.
- **Yours, locally.** Plain files, no account and no server. folderflow itself sends nothing anywhere. Your agent still sends what it reads to its model provider, as it always does.
- **Measured in public.** We'll publish how folderflow compares with a single long prompt, including where it loses.

Why this approach, and where it stops: [vision](docs/product/vision.md).

## What it won't do

- Cut footage, edit photos or mix audio. It plans, organises and writes around them.
- Send messages, or scrape websites for leads.
- Score job applicants, screen tenants, rank leads or grade students. You make those calls.
- Give legal, medical, tax or investment advice, or handle patient records.

## Install

Download one ZIP and add it to your agent's app: [how to install folderflow](docs/user/how-to/install.md). It's a test version, so work on a copy of your folder.

## Documentation

Start at the [documentation map](docs/README.md). Key pages:

- [Use cases](docs/product/use-cases.md): what you can do with it, step by step
- [Product requirements (PRD)](docs/product/prd.md): what each release contains, and every preset
- [Glossary](docs/product/glossary.md): the words folderflow uses
- [Roadmap](docs/product/roadmap.md)

## Contributing

You don't need to write code to help. Make an unclear sentence clearer, propose a preset for your kind of work, or question the plan.

- [Contribution guide](CONTRIBUTING.md): where to start, and how a change gets in
- [Your first contribution](docs/contributing/first-contribution.md): every step, with or without git
- [Contributing with an AI agent](docs/contributing/ai-agents.md): your agent already knows our rules, because it reads [AGENTS.md](AGENTS.md)

Everyone taking part follows the [code of conduct](CODE_OF_CONDUCT.md). Questions go to [support](SUPPORT.md), and security problems [in private](SECURITY.md). [Governance](GOVERNANCE.md) says who decides.

## License

[Apache-2.0](LICENSE). Copyright 2026 Archiom and Raju H. If you pass folderflow on, keep its [NOTICE](NOTICE) file with it.

Using it in your research? **Cite this repository**, on the right of its GitHub page, has the reference ready.

## Author

Created and maintained by **Raju H**: [buildwithraju.dev](https://buildwithraju.dev/) · [@raju-h](https://github.com/raju-h) · rajuhosseng@gmail.com

Built by [Archiom](https://archiom.io).
