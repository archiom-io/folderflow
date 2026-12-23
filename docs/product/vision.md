---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-23
---

# Vision

> **Stop re-explaining your work to AI.** Write it down once as folders, and any agent can run it, step by step, while you stay in charge.

## The problem

People increasingly hand repeatable work to AI agents: a video to plan, clients to contact, papers to turn into a review. Today that usually goes one of two ways.

- **One long prompt.** Fast to start, but everything is loaded every time. There's nothing to inspect between steps, and a mistake early on carries straight through to the end.
- **Orchestration code.** Graphs, queues and frameworks. Powerful, but it needs a developer to set up and change. It also hides the intermediate work from the person who owns the process.

Neither lets the person who knows the work see what state it's in, fix a step, and rerun it, without writing code.

## The idea

A folder structure can carry most of what orchestration code does:
- numbered stage folders give the order;
- a short brief in each folder says what that step reads, does and writes;
- the work in progress is plain files that a person can open, edit and save.

One agent, reading the right few files at the right moment, can then run a multi-step process. Anyone can open the folder and see where things stand. Van Clief and McDermott describe this approach and its limits in [[1]](../research/citations.md#1).

folderflow turns that idea into an installable **Agent Skill** plus a set of small tools. It's built for any agent that supports Agent Skills, such as Claude, Claude Code, ChatGPT & Codex, Grok Build (formerly Cursor), OpenCode, Google Antigravity, Hermes Agent and OpenClaw [[Agent Skills clients]](../research/citations.md#agent-skills-clients), [[Antigravity]](../research/citations.md#antigravity-skills). Install the skill once, open a folder, and ask. The tools need only standard Python, and the skill still works where Python isn't installed.

Supporting Agent Skills is what makes an agent compatible. We call an agent **tested** only after its install has been checked end to end, and we list those separately.

## What it looks like

**A messy folder, organised.** A client folder full of `final v2`, `Copy of (1)` and `OLD`/`NEW` drafts becomes a workspace with:
- one entry file saying where things are;
- one note per client with a status line;
- a kit holding your voice and your offer;
- a numbered flow for the work.

The agent waits until you name a backup, shows the plan, then copies, checks and only then removes. Footage, photos and other apps' project files stay exactly where they are.

**A weekly job, repeatable.** "Run this week's outreach":
1. The agent goes through your notes and lists who is due a message.
2. It drafts a personal note in your voice.
3. It stops at a review stage. You approve, edit or skip each draft, and you do the sending.

Next week it's the same steps, and last week's run is still there to compare.

**A video, planned and prepped.** "Plan and prep this week's video" gives you a script, notes on every clip, an edit plan, titles and captions. You film, you cut, you upload. Everything around that is done the same way every time.

**A pile of papers, turned into a review.** Every quote is checked word for word against its source. Every claim points to the finding behind it, and the list of what was left out says why.

**More of the same shape:**
- weekly client reports;
- one recording turned into a blog post, a newsletter and social posts, with every quote checked;
- interviews turned into a lecture;
- a code repo any coding agent can find its way around.

Each is a [use case](use-cases.md).

## Ready-made for your work

Nobody should have to design a folder structure to plan a video. So folderflow comes with **presets**: ready-made workspaces, each for one kind of work. The agent copies one, asks a few questions and fits it to you.

- **First:** video, client outreach and research.
- **Next:** podcasts, writing, teaching, translation, family history and job search.
- **After that:** photography, music, design, marketing, events and grants. Then data analysis, small-business records, customer support, real estate, legal document review and household papers.
- **Anything else:** describe how you work, and the agent builds the workspace with you.

The [PRD](prd.md#presets) lists what each preset sets up and the published practice it follows.

## What makes folderflow different: six bets

Each bet is a claim we will test, and every source is listed in [citations](../research/citations.md).

1. **What a script can check, a script checks.** Prose instructions are not free:
   - In one evaluation, context files raised agents' inference cost by over 20%, and model-generated ones brought no significant gain in success [[5]](../research/citations.md#5).
   - Instruction-following falls as the number of instructions grows: the best model tested followed about 68% of 500 [[2]](../research/citations.md#2).
   - Human-written guidance does help: `AGENTS.md` files were linked to 28.64% lower median runtime and 16.58% fewer output tokens [[6]](../research/citations.md#6).

   So folderflow keeps its written guidance short and moves every rule a script can check into its tools.
2. **One level of routing.** Pointing an agent through layers of index files sounds tidy. A 2026 study found a second routing level "never helps and sometimes breaks accuracy" [[7]](../research/citations.md#7). folderflow's routers point straight at content.
3. **Tools fail closed.** A checker that examined nothing reports failure, not success.
4. **Every run leaves a trail.** The approach's own description notes it gives observability but not traceability [[1]](../research/citations.md#1). Each folderflow run writes its own run folder with its inputs, hashes and verdicts, so you can see what was used, and two runs never overwrite each other.
5. **Measured, in public.** We will compare folderflow against a single long prompt, across more than one model family, and publish the results, including the cases where folderflow loses. The published description of the approach reports practitioner observations, all on a single model family, and says controlled comparisons would be needed [[1]](../research/citations.md#1).
6. **A ready-made start beats a blank page.** In one benchmark, curated skills raised scores by 28.8 points in natural science and 24.1 in media, against 11.6 in software engineering. Only 5 of its 87 tasks were media tasks, so we treat that figure with care. Skills that models wrote for themselves scored below having none [[8]](../research/citations.md#8). So a named person reviews every preset, and someone from the field tries it, or it says nobody has. Whether presets help as much as those skills did is for our evaluation to show.

## Who it's for

Anyone who repeats a process with an AI agent and wants to stay in charge of it: video creators, freelancers and consultants, researchers and students, and developers structuring a repo for coding agents.

None of that should require writing code. After computing, the most common tasks in people's work conversations with Claude are office and administrative work, arts and media, and education [[Economic Index]](../research/citations.md#economic-index). So setting up and running a folderflow workspace takes no terminal, git or Python.

See [personas](personas.md).

## What folderflow is not

The approach has known limits [[1]](../research/citations.md#1), and we keep them as non-goals:

- **Not a real-time multi-agent system.** Writing files between steps is too slow for tight agent-to-agent loops.
- **Not a multi-user service.** folderflow is local-first, with no server, queue or database.
- **Not an automatic branching engine.** Stages run in order; at a branch, a person or a gate decides.

We've drawn these lines ourselves:

- **Not a sender.** folderflow drafts; it never sends email or messages, posts or pays. Those stay with you and your own tools.
- **Not an editor.** It doesn't cut footage, retouch photos or mix audio. It plans, organises and writes around them.
- **Not a judge of people.** It doesn't score job applicants, rank leads or grade students. It puts the facts side by side, and you decide.
- **Not an adviser.** It gives no legal, medical, tax or investment advice, and isn't meant for patient records.
- **Not tied to one vendor.** The skill works with any agent that reads skills. Vendor-specific wiring lives in optional adapters.

## Where this goes

The [roadmap](roadmap.md) lists the milestones. The [PRD](prd.md) defines exactly what each release contains.
