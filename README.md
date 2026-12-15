# folderflow

**Stop re-explaining your work to AI. Write it down once as folders, and any agent can run it, step by step, while you stay in charge.**

> **Status: pre-alpha.** Nothing is released yet. This page describes what we're building. We're writing the product definition first, and the public interface may change until 1.0.0. See the [roadmap](docs/product/roadmap.md).

folderflow is an [Agent Skill](https://agentskills.io/specification) plus a few small tools. It turns a messy folder, or a process that lives in your head, into numbered stages with a short brief and a check at each one. Then you open the folder in your AI agent and say what you want done.

## Before and after

```text
Before                              After
client-stuff/                       client-outreach/
├── notes final v2.docx             ├── AGENTS.md          ← where to start, what goes where
├── Copy of leads (1).xlsx          ├── clients/           ← one note per client, with status
├── email draft OLD.txt             │   ├── acme.md
├── email draft NEW.txt             │   └── globex.md
├── acme stuff/                     ├── kit/               ← your voice, offer, rules
└── random/                         │   └── voice.md
                                    └── outreach/          ← the weekly flow
                                        ├── 01-research/
                                        ├── 02-draft/
                                        └── 03-review/     ← you approve before anything goes out
```

## What you'll be able to build

- **Client outreach:** one note per client, and a weekly flow that researches each one, drafts a personal message and waits for your approval. folderflow drafts and never sends.
- **Clean up a messy folder:** the agent backs it up, shows you the plan, then reorganises it without losing a file.
- **Weekly client reports:** same steps every week, and you can see and fix every draft.
- **Repurpose content:** one recording becomes a blog post, a newsletter and social posts, with every quote checked against the transcript.
- **Research into material:** interviews and papers become talks, lessons or docs, with sources you can trace.
- **A repo coding agents understand:** one entry file every agent reads, with folder rules checked in CI.

## Works with your agent

Built for any agent that supports [Agent Skills](https://agentskills.io/), such as Claude Code, Cursor, OpenCode, Google Antigravity, Hermes Agent and OpenClaw. Install the skill once, then open any folder and ask.

We'll mark each agent **tested** once its install has been checked end to end. Until then, support means the agent reads Agent Skills, not that we've tested it.

## Why it's different

- **You can see everything.** Every step's output is a plain file you can open, edit and rerun.
- **Checked by tools.** Rules a script can check are checked by a script, and the tools fail closed.
- **A trail for every run.** Each run records its inputs, hashes and verdicts in its own folder.
- **Yours, locally.** Standard-library Python, no account, no server, and the tools work offline. folderflow itself sends nothing anywhere. Your agent still sends what it reads to its model provider, as it always does.
- **Measured in public.** We'll publish how folderflow compares with a single long prompt, including where it loses.

Why this approach, and where it stops: [vision](docs/product/vision.md).

## Install

Not available yet. Install steps arrive with the first alpha (milestone M4).

## Documentation

Start at the [documentation map](docs/README.md). Key pages:

- [Product requirements (PRD)](docs/product/prd.md)
- [Use cases](docs/product/use-cases.md): what you can do with it, step by step
- [Glossary](docs/product/glossary.md): the words folderflow uses
- [Roadmap](docs/product/roadmap.md)

## Contributing

The contribution guide, code of conduct and issue forms are being written now (milestone M2). Until then, please hold off on pull requests. Questions are welcome at `support@archiom.io`.

## License

Apache-2.0. Copyright 2026 Archiom and Raju H. The license and notice files land with the contribution docs.

## Author

Created and maintained by **Raju H**: [buildwithraju.dev](https://buildwithraju.dev/) · [@raju-h](https://github.com/raju-h) · rajuhosseng@gmail.com

Built by [Archiom](https://archiom.io).
