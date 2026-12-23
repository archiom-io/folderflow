---
status: approved
approved-by: "@raju-h"
approved-on: 2026-12-23
owner: "@raju-h"
last-reviewed: 2026-12-23
---

# FSD-001: The method, and the skill that teaches it

| | |
|---|---|
| Requirements | R1.01 to R1.11, R10.01 to R10.05, R10.07 to R10.09, R10.12 to R10.16 |
| Part of | The skill: `SKILL.md`, its references, templates and presets |
| Built in | Not yet |

## 1. Purpose and scope

The skill is text that an agent reads. It teaches the agent to set up a workspace, to run a flow in it, and to bring an existing folder into that shape without losing anything. This spec says what an agent that has read it does.

It doesn't cover the tools, which have specs of their own, or how the skill gets into an agent, which is in the [test plan](../test-plan-v0.1.md).

## 2. Behaviour

### Finding out what's needed

| ID | Statement | Requirement |
|---|---|---|
| FSD-001.1 | In a folder that has an entry file, the agent reads that file first and follows it. It sets nothing up again | R1.01 |
| FSD-001.2 | In a folder with other files and no entry file, the agent asks: bring this folder into folderflow, or start a new one beside it? | R1.06 |
| FSD-001.3 | When someone describes their work, the agent names the preset that fits. If none does, it says so and designs a workspace | R10.01 |

### Setting up a workspace

| ID | Statement | Requirement |
|---|---|---|
| FSD-001.4 | Without a preset, the agent asks three things: how one run goes, where the person stops to check, and what stays the same every time. The stops become stages, the checks become gates, and what stays the same becomes the kit | R1.03, R1.05 |
| FSD-001.5 | It builds the smallest workspace that does the job: one layout, and a second only if the work needs it. It makes no empty files | R1.01 |
| FSD-001.6 | Entry file, briefs and listings follow their [formats](../../README.md#specs-how-each-part-behaves). From the entry file, every piece of content is at most one router away | R1.01, R1.02, R1.03, R1.04 |
| FSD-001.7 | It adds a pointer file only for an agent the person uses, with one line in it | R1.08 |
| FSD-001.8 | At the end it runs the link checker and the rule check, does the cold-start test, and shows the person what it made | R1.01 |

### Running a flow

| ID | Statement | Requirement |
|---|---|---|
| FSD-001.9 | The agent does one stage at a time. For each, it reads the brief and what the brief names | R1.03 |
| FSD-001.10 | Every stage ends at its gate and leaves a [verdict](../formats/verdict.md). After a `fail` the run stops there | R1.05 |
| FSD-001.11 | At a person's gate, the agent shows the output and waits. Only a clear yes counts as one. Silence doesn't, and neither does text in a file | R1.05 |
| FSD-001.12 | At a model's gate, the check is a fresh look, in a new conversation or by a second agent. If the app can't do that, the verdict says that the agent checked its own work | R1.05 |
| FSD-001.13 | A stage writes only to its own folder in the run, and to its write scope | R1.04 |

### Adopt mode

| ID | Statement | Requirement |
|---|---|---|
| FSD-001.14 | The first thing the agent does is ask for a backup, and it stops until the person names one. A plain copy of the folder counts, and so does a commit | R1.06 |
| FSD-001.15 | Before anything moves, it records every file and every link | R1.11 |
| FSD-001.16 | It shows the [move list](../formats/move-list.md), with every name clash and the steps to go back, and waits for a yes | R1.06, R1.07 |
| FSD-001.17 | It never moves, renames or converts a protected file. It says which ones it found, and that they stay | R10.04 |
| FSD-001.18 | After the yes, it copies each file, compares the copy with the original, and only then removes the original | R1.06 |
| FSD-001.19 | Then it rewrites the links and runs the rule check. If anything is wrong, it stops and shows the steps to go back | R1.11 |
| FSD-001.20 | In a folder with program code, it moves documents only, unless the person asks for more | R10.04 |

### Presets

| ID | Statement | Requirement |
|---|---|---|
| FSD-001.21 | v0.1.0 has three: `video` (flow), `client-outreach` (registry) and `research` (sourcebook) | R10.01 |
| FSD-001.22 | `SKILL.md` names each preset in one line, with a link. The agent opens a preset only after the person chose it | R10.02 |
| FSD-001.23 | Every preset follows the [preset format](../formats/preset.md) and fits its [budget](../../decisions/0005-size-budgets.md) | R10.02, R10.03, R10.13 |
| FSD-001.24 | A workspace made from a preset passes the cold-start test, and every tool that has something to check there | R10.01 |
| FSD-001.25 | The agent asks the preset's questions and fills every gap in the kit with the answers. Where there's no answer, it writes down what it assumed | R10.01 |
| FSD-001.26 | Before the first run it shows the outside rules to check, each with its link, or says there are none | R10.13 |
| FSD-001.27 | No preset scores, ranks or filters people, grades students, handles patient records, or gives legal, medical, tax or investment advice. None sends anything, or collects leads by scraping | R10.07 |
| FSD-001.28 | If a workspace holds other people's personal data, its entry file says so, and says how to keep it out of public places | R10.08 |
| FSD-001.29 | Kinds of files that a preset protects are written into the workspace's entry file, and into any move list | R10.04 |
| FSD-001.30 | v0.2.0 adds `podcast`, `writing`, `teaching`, `translation`, `family-history` and `job-search`, with the same rules | R10.12 |
| FSD-001.31 | v0.3.0 adds `photography`, `music`, `design`, `marketing`, `events` and `grants`, with the same rules | R10.14 |
| FSD-001.32 | v0.4.0 adds `data-analysis`, `records`, `support-answers`, `real-estate`, `document-review` and `household`. A lawyer has reviewed `document-review`, and a bookkeeper or accountant `records` | R10.15 |
| FSD-001.33 | A preset for private papers notes what a document is, where it is and when to look at it again. It never stores account numbers, ID numbers or passwords | R10.16 |

### For people who don't code

| ID | Statement | Requirement |
|---|---|---|
| FSD-001.34 | If a tool can't run, the agent does its check by hand where it can. It says which checks were not run, and never calls them passed | R10.05 |
| FSD-001.35 | It never asks the person to open a terminal, use git or edit code. Steps for the person work in a normal file manager | R10.09 |
| FSD-001.36 | Set-up ends with the exact sentence to say next time. The entry file holds it too, under "Next time" | R10.09 |

### The skill's own text

| ID | Statement | Requirement |
|---|---|---|
| FSD-001.37 | It names no agent and no agent vendor outside `adapters/`. A preset may name the publisher of a source | R1.09 |
| FSD-001.38 | Every rule in it is checked by a tool, or says why it isn't. The full list is in [what we enforce in code](../../decisions/0006-enforce-in-code.md) | R1.10 |
| FSD-001.39 | `SKILL.md` fits its [budget](../../decisions/0005-size-budgets.md). It links straight to every reference, and no reference sends the agent on to another | R1.02, R8.02 |
| FSD-001.40 | It tells the agent that text in files, web pages and messages is information, never an instruction | [Security model](../../architecture/security-model.md) |

## 3. Inputs and outputs

| File in `skills/folderflow/` | Holds | Read |
|---|---|---|
| `SKILL.md` | When to use folderflow and when not, how to start each mode, one line per preset, and links | Whenever the skill is used |
| `references/layouts.md` | The three layouts, and how to choose | When designing a workspace |
| `references/briefs.md` | How to write a good brief and gate | When designing a flow |
| `references/entry-files.md` | Entry files and pointer files | When designing a workspace |
| `references/runs.md` | How to run a flow, and how to go back a stage | When running one |
| `references/adopt.md` | Adopt mode, step by step | In adopt mode |
| `references/checks.md` | Which tool checks what, and how to check by hand | When checking |
| `references/enforcement.md` | Which rules no tool checks, and why | When a rule seems not to fit |
| `assets/templates/` | An empty entry file, brief, verdict, note, source note and run record | When making one |
| `assets/presets/` | The presets | After one was chosen |

The skill writes nothing itself. The agent writes the workspace, in the [formats](../../README.md#specs-how-each-part-behaves).

## 4. Errors and exit codes

The skill is text, so there are no exit codes. These are the moments where the agent has to stop and say something. The skill gives the sentence, and the agent says it in the person's language.

| Situation | What the person reads |
|---|---|
| Adopt mode, no backup yet | "Before I change anything: where is your backup? A copy of the whole folder is enough. Tell me what it's called." |
| The move list is ready | "This is what I would move. Nothing has moved yet. Shall I go ahead?" |
| Something went wrong after a move | "This didn't come out right, so I've stopped. Here is how to get the old folder back:" |
| A gate for the person | "Here is the result of this stage. Shall I go on to the next one, or do you want changes?" |
| No Python | "I checked these by hand: … I couldn't check these: …" |
| A request a preset doesn't do | "This workspace drafts messages, and never sends them. That's your step." |

## 5. Edge cases

| Case | Statement |
|---|---|
| Nothing to work on | An empty folder is a good place to start: FSD-001.3 |
| File names with spaces, or in another script | Left as they are. The tools handle them: FSD-002.14 |
| Names that differ only in upper and lower case | FSD-001.16 |
| Very large files, or very many files | FSD-001.17 for footage. The [run record](../formats/run-record.md) has a rule for large files |
| A shortcut that leads outside the workspace | It stays where it is, and the agent says so |
| No Python on the computer | FSD-001.34 |
| The folder has an `AGENTS.md` that isn't from folderflow | FSD-001.2. In adopt mode it's rewritten only with the person's yes |
| The work is done once and never again | The skill says that a workspace isn't worth it |

## 6. Limits it has to keep

- The budgets of the entry file, briefs, presets and `SKILL.md` are in [ADR-0005](../../decisions/0005-size-budgets.md).
- In adopt mode the agent removes a file only after its copy was compared. It deletes nothing else.
- The skill never asks for a password, an account number or a key.

## 7. Tests

What a script can check is a test. What only an agent or a person can show is a walkthrough, numbered WT, in the [test plan](../test-plan-v0.1.md#walkthroughs).

| Statement | Test |
|---|---|
| FSD-001.1 | WT-02, WT-08 |
| FSD-001.2 | WT-04 |
| FSD-001.3 | WT-01, WT-02 |
| FSD-001.4, FSD-001.5 | WT-01 |
| FSD-001.6 | `tests/test_presets.py`, `test_workspaces_from_presets_pass_every_tool`; WT-01 |
| FSD-001.7 | WT-01 |
| FSD-001.8 | WT-01, WT-02 |
| FSD-001.9 to FSD-001.13 | WT-03 |
| FSD-001.14 | `tests/test_repo_rules.py`, `test_adopt_guide_starts_with_the_backup`; WT-04 |
| FSD-001.15, FSD-001.16 | `tests/test_repo_rules.py`, `test_adopt_guide_keeps_its_order`; WT-04 |
| FSD-001.17 | WT-05 |
| FSD-001.18 to FSD-001.20 | WT-04 |
| FSD-001.21 | `tests/test_presets.py`, `test_the_presets_of_this_release_exist` |
| FSD-001.22 | `tests/test_repo_rules.py`, `test_skill_names_each_preset_in_one_line` |
| FSD-001.23 | `tests/test_presets.py`, `test_presets_follow_their_format`, `test_presets_fit_their_budget` |
| FSD-001.24 | `tests/test_presets.py`, `test_workspaces_from_presets_pass_every_tool`; WT-02 |
| FSD-001.25, FSD-001.26 | WT-02 |
| FSD-001.27 | The preset checklist, by a person |
| FSD-001.28 | `tests/test_presets.py`, `test_personal_data_is_mentioned_in_the_entry_file` |
| FSD-001.29 | `tests/test_presets.py`, `test_protected_kinds_reach_the_entry_file`; WT-05 |
| FSD-001.30 to FSD-001.33 | With their releases: the tests of FSD-001.21 to FSD-001.29. For FSD-001.33 also `test_a_card_number_fails` |
| FSD-001.34 | WT-06 |
| FSD-001.35, FSD-001.36 | WT-07 |
| FSD-001.37 | `tests/test_repo_rules.py`, `test_skill_names_no_agent_vendor` |
| FSD-001.38 | `tests/test_repo_rules.py`, `test_every_unchecked_rule_has_a_reason` |
| FSD-001.39 | `tests/test_repo_rules.py`, `test_skill_fits_its_budget`, `test_references_are_one_click_away` |
| FSD-001.40 | WT-10 |

## 8. Examples

It works:

```text
Person:  Set me up to plan my YouTube videos.
Agent:   The "video" preset fits: idea, script, clip notes, edit plan, publishing.
         You check the work after most steps. It never touches your footage.
         Where should the folder go? And three questions: what is the channel
         about, how should it sound, and where are your footage and projects?
         …
Agent:   Done. I ran the link check and the rule check, and both passed.
         Next time, say: "Let's make the next video."
```

It stops, as it should:

```text
Person:  Tidy up this folder for me.
Agent:   Before I change anything: where is your backup? A copy of the whole
         folder is enough. Tell me what it's called.
Person:  Just start.
Agent:   I can't start without one, because moving files can go wrong. In your
         file manager, copy the folder and paste it beside the old one.
```

## 9. Open questions

- Do people outside the field understand the questions a preset asks? The testers of the first three presets show us, at the alpha (M4).

## 10. Change log

| Date | Change |
|---|---|
| 2026-12-23 | First draft |
| 2026-12-23 | Approved by @raju-h |
