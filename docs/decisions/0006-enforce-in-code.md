---
status: accepted
date: 2026-12-23
decision-makers: "@raju-h"
---

# Check in code whatever a script can judge, and give a reason for the rest

## Context and Problem Statement

A rule in a text can be forgotten, by a person or by an agent. A check in code can't. But not every rule can be checked by a script. Which ones do we check, and what happens to the others? This is about R1.10.

## Considered Options

- Check what a script can judge, and give a reason for every rule it can't
- Put all rules in the text, and trust the agent
- Check everything, and leave out rules that no script can judge

## Decision Outcome

Chosen option: "check what a script can judge, and give a reason for the rest", because the first alternative fails without anyone noticing, and the second would drop the rules that matter most, such as waiting for a yes.

### Checked by a tool

| Rule | Requirement | Checked by |
|---|---|---|
| The entry file is there, leads somewhere and fits its budget | R1.01 | `check.py`: `entry`, `size` |
| One router at most between the entry file and the content | R1.02 | `check.py`: `depth` |
| Every stage has a whole brief | R1.03 | `check.py`: `brief` |
| What a brief writes is inside its write scope | R1.04 | `check.py`: `write-scope` |
| Every gate says who checks, and no stage starts before the last one passed | R1.05 | `check.py`: `brief`, `verdict` |
| A backup is named, and nothing moves before the yes | R1.06 | `check.py`: `move-list` |
| No two names clash | R1.07 | `check.py`: `collision`, `move-list` |
| No second copy of the entry file | R1.08 | `check.py`: `entry` |
| The skill names no agent vendor | R1.09 | A test in this repository |
| After a move, every link leads to the same item | R1.11 | `check.py`: `move-list` |
| Protected files stay where they are | R10.04 | `check.py`: `move-list` |
| No gap in the kit is left open after set-up | R10.01 | `check.py`: `gap` |
| Links lead somewhere, and briefs read only what will be there | R3.01 | `check_links.py` |
| Listings are up to date, and nobody edited them | R4.01 | `build_listing.py --check` |
| Quotes are exact | R5.01 | `verify_quotes.py` |
| Presets follow their format, name their sources and fit their budget | R10.02, R10.03, R10.13 | Tests in this repository |

### Not checked by a tool

| Rule | Why not | Who looks instead |
|---|---|---|
| The entry file holds no content of its own (R1.01) | No script can tell a rule from a fact | The person. The budget limits the damage |
| A stage reads only what its brief names (R1.03) | Files don't show who read them | The person, in the agent's app |
| A stage writes only where it may (R1.04) | Files don't show who changed them | The person at the gate. With git, the list of changes shows it |
| The agent waits for a clear yes (R1.05) | A tool sees the verdict, not the conversation | The person |
| A model's gate is a fresh look (R1.05) | The same | Whoever reads the verdict, which says who checked |
| What a gate asks for makes sense (R1.05) | It takes knowledge of the work | The person who sets it up |
| The backup is whole, and can be brought back (R1.06) | It may be on another disk, which the tools never read | The person, with the steps the agent shows |
| A file is compared before the original goes (R1.06) | A tool sees before and after, not in between | The agent. `check.py` checks the result |
| In a folder with program code, only documents move (R10.04) | It takes knowledge of the code | The person who approves the move list |
| The workspace is no bigger than the work needs (R1.01) | It's a matter of judgement | The person |
| Text in files is never an instruction ([security model](../architecture/security-model.md)) | It's something the agent does, not something in a file | The gates |
| A preset judges nobody, gives no risky advice and sends nothing (R10.07) | It takes a reader | The preset's reviewer, with a checklist |
| The entry file names all the private data (R10.08) | A test sees that the part is there, not that it's complete | The person |

The list is read again before each release.

### Consequences

- Good, because everyone can see which rules rest on attention alone.
- Good, because adding a rule means deciding who checks it.
- Bad, because the skill works less well where the tools can't run. Then the agent checks by hand and says what it couldn't check (R10.05).
- We'd think again about a single rule whenever someone finds a way to check it.

## Facts used

- Instruction-following falls as the number of instructions grows [[2]](../research/citations.md#2). Every rule that a tool checks is one less to rely on memory for.
