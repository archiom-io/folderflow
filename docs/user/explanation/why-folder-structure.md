---
status: draft
type: explanation
owner: "@raju-h"
last-reviewed: 2026-12-25
---

# Why it's only folders and files

folderflow has no app, no account and no database. It's a folder with text files in it. Why does that help an AI agent, and when doesn't it?

## The short answer

An agent forgets everything between two conversations. A folder doesn't. If the folder says what the work is, what comes next and what's been approved, any agent can go on from there, and so can you.

## What goes wrong with one long prompt

- **Rules get lost.** The more instructions a model gets at once, the fewer of them it follows. In one test, the best of 20 models followed about 68% of 500 [[2]](../../research/citations.md#2).
- **You can't look inside.** If the result is wrong, you can't see at which step it went wrong.
- **It doesn't last.** Next week you explain it all again, a little differently.

## What the folder does instead

- **One stage at a time.** The agent reads one short brief and what it names, not everything you've ever written down. The idea of using folders this way has been described in a paper [[1]](../../research/citations.md#1).
- **A file after every stage.** You can open it, change it, and go on from there.
- **A check before the next stage.** A mistake in the idea is cheap to fix. The same mistake in a finished video isn't.
- **Your rules in one place.** Change your voice once, and every stage uses the new one.

## What it costs

- **You have to look.** The checks take your time. If you say yes to everything unread, they're worth nothing.
- **A short file helps, and a long one can hurt.** One study found that files with instructions for agents made the work over 20% more expensive, and that files written by a model didn't noticeably help [[5]](../../research/citations.md#5). Another found that they saved time [[6]](../../research/citations.md#6). Both looked at programming, not at work like yours. So we keep these files small.
- **It's more than you need for a job you do once.** Then just ask your agent.

## When something else is better

- Many people have to work on the same thing at the same moment.
- Things have to happen by themselves, day and night.
- There are many thousands of entries. A real database is better then.

## What we don't know yet

We haven't measured whether folderflow makes your work better or faster. We'll compare it with a single long prompt and publish the result, also where folderflow loses. When that's planned is in the [roadmap](../../product/roadmap.md).
