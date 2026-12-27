# Briefs and gates

A brief is the short file inside a stage, `flow/02-script/BRIEF.md`. An agent that has never seen this workspace has to be able to do the stage with it. Copy the [template](../assets/templates/BRIEF.md) and fill it.

## The four parts

The part names stay in English, so that the tools find them. The rest can be in the person's language. Each part is a list.

| Part | What goes in it |
|---|---|
| `## Reads` | Each file or folder the stage needs, one per line, and nothing it doesn't |
| `## Does` | The steps |
| `## Writes` | Each file or folder it makes, one per line. List only what every run makes: once the stage has passed, a tool looks for all of it. Mention anything else in the text of a line, without `code` |
| `## Gate` | First who checks, then what has to be true |

A fifth part, `## Write scope`, is only for a stage that writes outside its own folder of the run. It's a list of links to those places. It's never the whole workspace, `runs/` or the flow.

## Links and names in code

**Link to what stays. Name in `code` what the run brings.**

- What's the same in every run gets a link that starts from the brief's own folder: `[Voice](../../kit/voice.md)`.
- What belongs to one run stands in `code` and starts from the run folder: `inputs/notes.md` or `01-idea/idea.md`. Under Writes, it starts with the stage's own name.
- A folder ends with a slash: `03-draft/messages/`.

Under Reads, every path in `code` is either in `inputs/` or something that an earlier stage writes, spelled the same way. That's how the stages fit together.

## A good brief

- **It says what to do, not how to think.** "Write three titles, each under 60 characters" beats "be creative".
- **It names, and doesn't repeat.** The voice is in the kit, so the brief links there.
- **It's short:** 4 KB (4,096 bytes) at most. If it doesn't fit, move the rules to the kit, or split the stage.
- **It says what kind of file it makes,** if someone else gets the result. Ask the person what they send today. Text to paste into an email has no `#` or `**` in it.
- **It reads little.** Everything on the list costs attention. Leave out what's only nice to know.

## A good gate

The first line says who checks: `- Checker: person`, `- Checker: script` or `- Checker: model`.

| Checker | Choose it when |
|---|---|
| `person` | It's a matter of taste, of facts only they know, or it can't be undone. Also whenever other people will see the result, or a person's future depends on it |
| `script` | A script can tell. The next line says which one to run, and what counts as a pass |
| `model` | It takes reading, but no judgement that belongs to the person: "every fact in the draft is also in the notes" |

Then write at least one line that is either true or not:

| Too vague | Better |
|---|---|
| The script is good | It takes less than eight minutes to read aloud |
| Facts are checked | Every fact in it is also in `01-idea/idea.md` |
| The tone fits | It breaks none of the rules in the voice file |

Ask the person what they look for when they check this today. That's usually the gate. If in doubt, let a person check. They can change it once they trust the stage.
