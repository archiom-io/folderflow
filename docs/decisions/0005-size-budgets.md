---
status: accepted
date: 2026-12-23
decision-makers: "@raju-h"
---

# Set size budgets in bytes, and keep them small

## Context and Problem Statement

An agent reads the entry file on every task, and a brief at every stage. The longer they get, the more they cost and the more rules get lost. How big may each file be, and how do we measure it so that anyone can check? This is about R1.01, R4.02, R8.02 and R10.02.

## Considered Options

- A file size in bytes
- A number of tokens, the units a model reads
- A number of lines
- No fixed limit, only advice

## Decision Outcome

Chosen option: "a file size in bytes", because every file manager shows it. Tokens differ from model to model and need a tool to count, and one line can hold a page of text.

| File | Budget | What happens above it |
|---|---|---|
| Entry file, `AGENTS.md` | 4 KB (4,096 bytes) | A finding |
| Brief, `BRIEF.md` | 4 KB (4,096 bytes) | A finding |
| Listing, `_listing.md` | 32 KB (32,768 bytes) | A warning, from v0.2.0 on |
| Preset, all its files together | 32 KB (32,768 bytes) | It doesn't ship |
| `SKILL.md` | 16 KB (16,384 bytes) and under 500 lines | It doesn't ship |

**What that means:** 4 KB is about a page and a half of English, or somewhere between 1,000 and 1,500 tokens. The entry files of our three trial workspaces took between 250 and 500 bytes, and their briefs less than 400. A line in a listing with two fields takes about 70 bytes, so 32 KB holds around 450 notes.

These are starting values. The evaluation (M7) tests them, and a new decision record changes them if they're wrong.

### Consequences

- Good, because the limit is easy to see, and the same for every agent and every language.
- Good, because a full file has to send details to another file, where they're read only when needed.
- Bad, because bytes only stand in for tokens. In scripts such as Chinese, a character takes three bytes. We assume that it also takes more tokens than a Latin letter.
- Bad, because a long but good entry file fails the check.
- We'd think again if the evaluation showed that larger files do better.

## Facts used

- Models follow fewer of their instructions as the number grows. The best of 20 models followed about 68% of 500 [[2]](../research/citations.md#2).
- Short skills beat exhaustive ones. Half of the 767,425 skill files in that study were smaller than 4.8 KB [[8]](../research/citations.md#8).
- A stage in the method we build on is meant to load 2,000 to 8,000 tokens [[1]](../research/citations.md#1).
- `SKILL.md` should stay under 500 lines and 5,000 tokens [[Agent Skills]](../research/citations.md#agent-skills).
- Claude Code advises less than 200 lines for its own file [[Claude Code]](../research/citations.md#claude-code-memory). Codex reads 32 KiB of such files in total [[Codex]](../research/citations.md#codex-agents), and OpenClaw 20,000 characters of each [[OpenClaw]](../research/citations.md#openclaw-prompt). Our limits stay well below all three.
- For Claude, a token was about 3.5 English characters, and newer models use about 30% more tokens for the same text [[Claude glossary]](../research/citations.md#claude-glossary).
