---
status: draft
type: how-to
owner: "@raju-h"
last-reviewed: 2026-12-27
---

# How to install folderflow

You do this once. After that, your agent has the folderflow skill and you only talk to it.

> **This is a test version.** It's for people who want to help us find mistakes. Work on a copy of your folder, not on the only one you have. The steps come from each app's own help pages, and we haven't tried them in the apps yet.

**Before you start:** you need an app whose agent can use skills. Which plans include them is below.

## 1. Download the ZIP

Open the [releases page](https://github.com/archiom-io/folderflow/releases). Under the newest version, find "Assets" and click the file that starts with `folderflow-` and ends in `.zip`. Leave the two "Source code" files alone: they hold the whole project, not only the skill.

## 2. Add it to your app

### Claude

Every plan can use skills, the free one too [[Claude skills]](../../research/citations.md#claude-skills).

1. In the settings, under "Capabilities", switch on code execution. It may be called "Create and edit files".
2. Click "Plugins" at the side, then "Add" and "Upload plugin". If you see "Customize" instead, go to "Skills" there, click "+", then "Create skill" and "Upload a skill".
3. Choose the ZIP. Don't unpack it first.

To let it work in a folder on your computer, use Cowork in the desktop app. That needs a paid plan [[Claude Cowork]](../../research/citations.md#cowork).

### ChatGPT

OpenAI lists skills for Business, Enterprise, Healthcare and Edu, and not for personal plans [[ChatGPT skills]](../../research/citations.md#chatgpt-skills).

1. Go to "Skills" and click "Add", then "Upload from your computer".
2. Choose the ZIP, and wait until ChatGPT has scanned it.

To let it work in a folder on your computer, use the desktop app [[ChatGPT folders]](../../research/citations.md#chatgpt-folders).

### An agent that looks for skills in a folder

Unpack the ZIP. You get one folder called `folderflow`, with a file `SKILL.md` in it. Put that folder here:

| Agent | Place |
|---|---|
| Claude Code [[source]](../../research/citations.md#claude-code-skills) | `.claude/skills/` in your home folder |
| Codex [[source]](../../research/citations.md#codex-skills) and the Antigravity app [[source]](../../research/citations.md#antigravity-skills) | `.agents/skills/` in your home folder |

Folders that start with a dot are often hidden. If you can't find the place, ask the agent itself: "Put this folder with your other skills." For another agent, look for "skills" in its help pages.

## 3. Check that it worked

Start a new conversation and ask: "What can folderflow do for me?" The agent should name three ready-made workspaces: one for videos, one for finding clients and one for research.

**If it didn't:** start the app again, and look whether the skill is switched on. Still nothing? [Tell us](../../../SUPPORT.md) which app and which version you use.

**Python isn't needed.** If your computer has Python 3.11 or newer, the agent can run more checks by itself.

## Later: a newer version, or none

- **Update:** remove the old skill, then add the new ZIP the same way. Folders that you set up before stay as they are.
- **Remove:** delete the skill in your app, or delete the `folderflow` folder from the place above. Your own folders keep working, because they're only files.

**Next:** [plan your first video](../tutorials/getting-started.md), or [start from another preset](start-from-a-preset.md).
