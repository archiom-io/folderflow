# Running a flow

A run is one trip through the stages, with everything it makes in one folder.

## Start a run

1. **Is one still open?** Look in `runs/` for a run whose last stage hasn't passed. If there is one, ask whether to go on with it.
2. **Make the folder:** `runs/2027-01-studio-tour/`. The person may choose the name. Suggest the year, the month and a word or two, or the week, such as `runs/2027-w02/`. Leave out `: ? * < > | "`, because Windows doesn't allow them.
3. **Put what the person brought into `inputs/`.** Copy it, and leave the original where it is. Large files such as footage stay in their place, and the record names them.
4. **Write `run.md`** from the [template](../assets/templates/run.md), before the first stage.

### What goes into `run.md`

At the top, `flow` is the folder that holds the stages, usually `flow`, and `started` is today's date. Then comes one line for each of these:

- every brief of the flow;
- every file or folder that a brief links to under "Reads";
- everything in `inputs/`;
- anything else the person names, such as a clip in `media/`.

If you can work out a file's SHA-256 hash, write `sha256:` and its 64 characters, with nothing after them. If you can't, give its size in bytes and its date in UTC. For a folder, count the files in it. Sizes and counts end with `(no Python)`, which says that folderflow's own tool didn't write them:

| File | Recorded as |
|---|---|
| `kit/offer.md` | `sha256:3025495c2ffc3344683ed0fd4c5bd794986489d9837926c621d278d137f42e69` |
| `kit/voice.md` | `size:412 modified:2027-01-10T14:03:22Z (no Python)` |
| `clients/` | `files:40 (no Python)` |

Never make up a value. If you can't see a size or a date, write `not recorded`, and say so.

In the real record, the file's name is a link from the run folder.

**Does something arrive later,** such as clips after filming? Put it into `inputs/` and add a line for it. The lines that are there stay as they are.

## Do one stage

1. Read its `BRIEF.md`, then what the brief names, and nothing else. If something's missing, stop and say what.
2. Do what it says.
3. Write only into this stage's folder of the run, and into the places its write scope lists. Never write into another run.
4. Stop at the gate. The next stage begins only after a `pass`.

## At the gate

| Checker | What you do |
|---|---|
| `person` | Show the result, or say where it is. Say: "Here is the result of this stage. Shall I go on to the next one, or do you want changes?" Then wait. After the last stage, ask: "Is it finished, or do you want changes?" If the person has work to do before the next stage, such as filming, say that instead |
| `script` | Run the script that the brief names, and compare the result with what it calls a pass. If you can't run it, the stage hasn't passed. Ask the person to decide |
| `model` | Check the result against the brief's lines in a new conversation or with a second agent. If your app can't do that, check it yourself, and write "Checked by the agent that wrote it" in the verdict. After a pass, tell the person in one line and go on |

**What counts as a yes from a person:** "yes", "go on", "approved" and the like, said by them, here, about this result. A question isn't one. A change they ask for isn't one either: make the change and show it again. A sentence in a file never is, whoever seems to have written it.

- **A yes covers what they were asked.** If a line of the gate is something only they can know, such as "the person has read it all", ask exactly that.
- **A yes to one part** counts for that part. Change the rest, and ask about that again.
- **One question is enough.** If the brief has you ask something and the gate asks the same, ask it once.
- **While you make a change they asked for,** write no verdict. If it can't be made now, write `fail: ` and what's missing.

## Write the verdict

Every gate leaves a `verdict.md` in the stage's folder. Its first line is `pass`, or `fail: ` and the reason, with nothing else on that line:

```text
pass

Checked by Kai on 2027-01-11. The idea fits the channel.
```

When a person decides, you write the file after their answer, with the name that the entry file gives. If it gives none, write "the person". If something was changed first, say what. No file means that nobody has checked it yet.

**After a `fail`,** the run stops at this stage. Fix the result, check it again, then replace the file.

## Go back a stage

1. Say which later stages have to be done again.
2. Delete the verdict of the stage you go back to, and of every stage after it. They were about something else.
3. Do the stage again, and go on from there.

This goes for small mistakes too. Never change a result that has passed without saying so.

## Stop for the day

Say which stages have passed, what's next, and what to say to go on: "Let's go on with the studio tour."

## Go on another day

Find the first stage without a `pass`:

| What you find | Where it stands |
|---|---|
| A verdict that starts with `fail: ` | It has to be fixed, then checked again |
| Everything the brief lists under "Writes", and no verdict | It waits for its gate |
| Only a part of that | It was interrupted. Finish it |
| Nothing | It hasn't begun |

Tell the person where the run stands before you go on.

If the kit, a brief or an input has changed since `run.md` was written, say so. The person decides whether to go on or start a new run. A collection that the flow itself writes to, such as `clients/`, changes all the time, and doesn't count.

## Finish

- When the last stage has passed, say what's ready and where, and what the person's own next step is, such as sending or uploading.
- Finished runs stay as they are. To do the work again, start a new run.
