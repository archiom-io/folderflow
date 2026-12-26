---
status: draft
type: tutorial
owner: "@raju-h"
last-reviewed: 2026-12-26
---

# Plan your first video with folderflow

You'll set up a folder for a small video channel and take one video from an idea to a script. You only talk to your agent. There's no terminal and no code.

> **Not released yet.** The skill is written but hardly tried, and install steps come with the first alpha, milestone M4 in the [roadmap](../../product/roadmap.md). Until then, this page shows what to expect.

**You need:** an AI agent that has the folderflow skill and may open a folder on your computer, and an idea for a short video. If you have none, use ours: how to repair a chipped cup.

1. Tell your agent:

   > Use folderflow. Set me up to plan my videos.

   It names the "video" preset, says what it sets up, and says that it never touches your footage.

2. Say yes, and choose a place for the folder, such as `Documents/my-videos`.

   Now it asks a few questions: what your videos are about, how they should sound, where your footage is. Answer in your own words. It also asks which name to write down when you approve something. You can skip a question, and the agent then writes down what it assumes.

3. Look at what it made. Open the folder in your file manager:

   ```text
   my-videos/
   ├── AGENTS.md     where the agent starts
   ├── kit/          your voice, your title rules, your checklist
   ├── flow/         the five stages
   ├── media/        for footage
   └── runs/         one folder for each video
   ```

   Open `kit/voice.md`. Does that sound like you? Change what doesn't fit. It's your file, and the agent reads it every time.

4. Start the video:

   > Let's make the next video. It's about repairing a chipped cup.

   The agent makes a folder for this video in `runs/`, writes down up to three ideas, and stops.

5. Choose an idea, or ask for changes. The agent goes on only after a clear yes.

6. Read the script. It's in the folder of this video, under `02-script`. You can edit the file yourself, or tell the agent what to change. Read it aloud once: that's what this check is for. The agent also lists the facts in it. Check those that nobody has checked yet, or cut them.

7. Say yes to the script, and stop there. The next step is yours: film it.

**You've done it.** You have a folder that remembers how you work, and a script you approved. When you're back with your clips, say "Let's go on with the cup video". The agent finds the place where you stopped.

**Next:** see what the other [presets](../reference/presets.md) do, or read [why it's only folders and files](../explanation/why-folder-structure.md).
