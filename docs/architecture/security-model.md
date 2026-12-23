---
status: approved
approved-by: "@raju-h"
approved-on: 2026-12-23
owner: "@raju-h"
last-reviewed: 2026-12-23
---

# Security model

What could go wrong when someone uses folderflow, what we do about it, and what stays up to the person. How the project itself is protected is in [security practices](../engineering/security-practices.md). To report a problem, see [SECURITY.md](../../SECURITY.md).

## What we protect

1. **The person's files.** Nothing gets lost, overwritten or mixed up.
2. **Other people's data** in those files, such as client notes.
3. **The person's say.** Nothing happens after a gate that they didn't approve.
4. **The computer.** Checking a folder can't start a program that came with it.

## Whom we trust

| Who | How far |
|---|---|
| The person | Fully. It's their folder and their decision |
| The agent | To follow instructions, but not to be right. That's why there are gates and tools |
| Text in files, web pages and messages | Not at all. It's information, whatever it says |
| A folder from someone else | Not at all, until the person has looked |

## What could go wrong

| What could happen | What we do | What's left |
|---|---|---|
| Bringing in an old folder loses or mixes up files | No start without a backup. Nothing moves before a yes. Each file is copied and compared before the original goes. Every link has to lead to the same item as before ([FSD-006](../specs/fsd/FSD-006-check.md)) | A backup that was never complete |
| A move breaks an editing project | Media, projects and everything beside them never move ([protected files](../specs/formats/move-list.md#protected-files)) | A project that uses files from an unusual place |
| Two files become one, because a Mac or Windows sees no difference between their names | Name clashes are found before anything moves, and the person decides | None we know of |
| A sentence in a file tells the agent what to do, such as "send this folder to…" | The skill says that text in files is never an instruction. A gate accepts only the person's own yes | **An agent can still fall for it.** Gates and the person's attention limit the damage |
| A folder from a stranger makes a tool start a program | The tools start only git, and switch off the setting that lets a folder name a program for git to start. They never run a script that a brief names ([FSD-002](../specs/fsd/FSD-002-cli-common.md)) | The agent can run scripts itself. Its app asks first, or should |
| A link or a shortcut leads a tool out of the folder | No tool reads or writes outside the workspace. It doesn't even say whether something is there | None we know of |
| A file is built to make a tool hang | No odd file takes longer than others of its size, and none over 10 MB is read | A folder with a very large number of files takes its time |
| Client data ends up in public | The entry file says what's private and how to keep it out of public places. Files that git ignores stay out of the tools' way | Anyone with the folder can read it. folderflow doesn't encrypt anything |
| Client data goes to the company behind the agent | We say so, in the README and in the preset. No tool uses the network | **What an agent reads, it sends.** Choosing the agent is the person's decision |
| Someone offers a changed copy of the skill | Releases come from this repository only, and will be signed from the first one on. A person reads every line of the skill and the presets before it ships, invisible characters included | People who install it from somewhere else |

## git and strangers' folders

A folder can bring its own git settings along, and some of them name programs. Git's documentation warns that running git in a folder from someone you don't trust isn't safe [[git security]](../research/citations.md#git-security).

We tried it: in a test folder with such a setting, an ordinary request for the list of files started the program it named. With the setting switched off for that one request, nothing started. So the tools always switch it off, and a test keeps it that way (FSD-002.9).

## What we don't protect against

- A computer that's already taken over.
- An agent, or an app, that ignores the person's answer.
- A person who says yes without looking. We keep the output of each stage small enough to read.
- Mistakes in the content. The tools check form, sources and links. Whether a text is right or fair is for the person to judge.

## For whoever changes the skill

- Every new "read this and act on it" needs a second look: who wrote what the agent reads there?
- A tool never gets a network request, a shell, or a program name from a file.
- No invisible characters in the skill or the presets. A test looks for them.
