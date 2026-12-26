# Entry files and pointer files

## The entry file

`AGENTS.md`, in capitals, at the top of the workspace. It's the first file an agent reads, every time. It says what the workspace is for and where to go, and nothing more. Copy the [template](../assets/templates/AGENTS.md) and fill it.

| Part | Needed | What it says |
|---|---|---|
| Title and a sentence or two | Always | What the workspace is for, and what it doesn't do |
| `## Where to go` | Always | A table with one line per kind of task, and a link to where that work starts |
| `## Always` | Always | How a run is kept, so that an agent without this skill can go on with one, and the few rules that hold for every task |
| `## Protected files` | If there are any | What must never move: a folder such as `media/`, an ending such as `.pdf`, or a path, each in `code` at the start of its line. For another drive, give its name and the folder, such as `STUDIO-DISK/footage/` |
| `## Private data` | If it holds other people's personal data | What it holds, and how to keep it out of public places |
| `## Next time` | Always | The exact sentence that starts the next run |

**Keep it small:** 4 KB (4,096 bytes) at most. It costs attention in every task, also in those it doesn't help.

**What doesn't belong in it:** facts, details about clients, and the steps of one task. Put those in the file it links to.

**One step to everything.** Whatever someone needs is behind one link, or behind one listing and then a link. A link to a folder, such as `flow/` or `kit/`, covers what's in it. Never let one page of links lead to another.

**Private data.** If there are clients, leads, interviews or anyone else's details, say what's there and add these three points in your own words:

- Keep this folder out of public places, such as a public repository or an openly shared drive.
- The agent sends what it reads to the company that runs its model.
- If someone asks to be left out, delete or change their note, and say what was done.

**An `AGENTS.md` is already there,** and it isn't from folderflow? Rewrite it only with the person's yes, and show them what changes.

## Pointer files

Some agents look for another file name. If the person uses such an agent, add a file with that name and this one line in it:

```text
@AGENTS.md
```

- In a folder further down, the line gives the way back up, such as `@../AGENTS.md`.
- Never copy the entry file's text. Two copies drift apart as soon as one of them changes.
- Add one only for an agent that the person uses. Not sure which file name it looks for? Look it up in that agent's own help pages, or leave it out.
