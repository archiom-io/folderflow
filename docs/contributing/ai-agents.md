---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-26
---

# Contributing with an AI agent

Use any AI agent you like. Our rules for agents are in [AGENTS.md](../../AGENTS.md), and most tools read that file by themselves. This page is for you, the person using one.

## Four rules

1. **You've read the whole change, you can explain it, and you're responsible for it.**
2. **You sign it off, never the agent.** The [sign-off](../engineering/git-workflow.md#sign-off) certifies where a change comes from. Only a person can do that.
3. **You say which AI tools helped**, in the pull request. It doesn't count against you.
4. **Nothing gets posted without your OK.** An agent doesn't open issues or pull requests, or write comments, on its own.

If you can't answer questions about your change, we'll close it.

Other projects have come to similar rules. The Linux kernel doesn't let agents add a sign-off either [[Linux kernel]](../research/citations.md#linux-ai). LLVM requires a person in the loop, and asks people to say when they used AI [[LLVM]](../research/citations.md#llvm-ai). Python expects you to be able to explain your change [[Python]](../research/citations.md#python-ai).

## How to go about it

1. **Get the repo onto your computer** and start a branch: steps 1 to 3 of [your first contribution](first-contribution.md#on-your-computer).
2. **Open the repo's top folder** in your agent, not a folder inside it. Then check that it has read our rules, as shown below.
3. **Ask for a plan first.** "Read issue 12 and tell me what you'd change. Don't edit anything yet."
4. **Let it work on one topic at a time**, and start a new conversation for the next one. Small changes are easier for you to read, too.
5. **Have it commit its work**, without a sign-off. New files only show up in the next step once they're committed.
6. **Read the result yourself**, line by line, with `git diff main`. Open every source it cites, and check that it says what's claimed.
7. **Sign it off.** Once you've read everything, one command adds your sign-off to every commit on your branch:

   ```bash
   git rebase --signoff main
   ```

8. **Open the pull request**, and fill in "AI tools used". For example: "Claude Code wrote the first draft, and I rewrote the second half."

If your tool adds a line about itself to the commits, such as `Co-Authored-By`, leave it in.

## What each tool reads

Checked on 2026-12-23 in each maker's own documentation. The links are in [citations](../research/citations.md#ai-coding-tools).

| Tool | Reads our `AGENTS.md`? | See what it loaded |
|---|---|---|
| Claude Code | Yes, through `CLAUDE.md` | `/context all`, under "Memory files" |
| Google Antigravity | Yes | In the app: Settings, your project, Customizations |
| Codex | Yes | Ask it: "Summarize the current instructions." |
| Grok Build (formerly Cursor) | Yes | Ask it the same |
| OpenCode | Yes | Ask it the same |
| Hermes Agent | Yes | `/context` |
| OpenClaw | Yes, when it works in the repo's folder | `/context list` |
| GitHub Copilot | In its cloud agent, in code review on GitHub.com and in VS Code chat. Its docs don't list it for other editors, or for chat on GitHub.com | Ask it the same |
| Gemini CLI | No. It looks for `GEMINI.md` | Use the sentence below |

**Another tool, or not sure?** Start with this sentence:

> Read AGENTS.md in the top folder, and follow it for everything we do here.

## Why there's no file for each tool

- **It wouldn't be read.** Tools look for file names they know. None of the tools above looks for a file such as `agents/antigravity.md`.
- **Copies drift apart.** Change a rule in one of five files, and four are wrong.

So the rules live in one file, and `CLAUDE.md` is a single line that points to it. If a tool you use needs a pointer of its own, tell us in an issue.

We keep `AGENTS.md` short on purpose. In one study, agents followed the instructions in files like this. But an overview of the repo didn't help them find their way, and the files raised costs by over 20% [[5]](../research/citations.md#5). So ours has rules, and no tour of the folders.

## What went wrong for us

We build folderflow with an agent ourselves. These mistakes cost us the most in the first six rounds of work, so the rules in `AGENTS.md` cover them:

| What happened | What helps |
|---|---|
| A commit was said to be signed off, and wasn't. Four times | Run `python3 tools/check_commits.py`, and believe only that |
| A GitHub run failed because no Mac was free. We started a similar one the next day, and it failed the same way | Find the cause, and remove it before the next try. Test on your own computer |
| One conversation went on for days, and the agent often had to take it all in again, for example after a long break | One conversation per topic. Leave notes in a file for the next one |
| Whole files were printed to find one line | Search first |
| Connectors for mail, shops and design were loaded all the time, and never used | Turn them off in your tool for this project. A rule asks an agent not to call them, but in Claude Code, for example, their names and instructions still take up room [[Claude Code costs]](../research/citations.md#claude-code-costs) |
| Pages still said "not built yet" about things that were | Search the docs for what your change makes untrue |

## Your own preferences

Want shorter answers, or answers in your own language? Keep that out of the shared files.

- **Claude Code:** put it in `CLAUDE.local.md`. Git ignores that file here.
- **Codex:** put it in `~/.codex/AGENTS.md`, in your home folder.
- **Other tools:** look for "global" or "user" rules in their settings.

**Don't add an `AGENTS.override.md` to this folder.** Codex and Hermes Agent would read it instead of our rules, not in addition to them.
