---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-23
---

# Use cases

Each use case names its persona ([personas](personas.md)), what starts it, the steps and the result. It also lists the requirements it depends on ([requirements](../requirements/requirements.md)).

| If you want to | See |
|---|---|
| Start from something ready-made | [UC-11](#uc-11-start-from-a-preset) |
| Plan and prep videos | [UC-12](#uc-12-plan-and-prep-a-video) |
| Find clients and write to them | [UC-09](#uc-09-find-clients-and-run-outreach) |
| Turn sources into a review, a lecture or a draft | [UC-13](#uc-13-turn-papers-into-a-review), [UC-05](#uc-05-build-a-sourcebook-with-checked-quotes) |
| Clean up a messy folder | [UC-03](#uc-03-bring-an-existing-folder-into-folderflow) |
| Set up any other repeating job | [UC-01](#uc-01-design-a-new-workspace-from-a-described-process), [UC-02](#uc-02-run-a-flow-with-a-gate-at-every-stage) |
| Do another kind of work, such as photography, grants or household papers | [Every planned preset](prd.md#presets) |
| Structure a repo for coding agents | [UC-03](#uc-03-bring-an-existing-folder-into-folderflow), [UC-04](#uc-04-check-a-workspace-in-ci) |

## UC-01: Design a new workspace from a described process

- **Persona:** P1 Maya
- **Trigger:** "Set up a workspace for my weekly client report."
- **When:** no preset fits. If one does, start with [UC-11](#uc-11-start-from-a-preset).
- **Steps:**
  1. The agent asks how one run goes, where she stops to check, and what stays the same every week.
  2. Her pauses become stages, her checks become gates, and her fixed rules become the kit.
  3. The agent builds the smallest workspace that carries the work: entry file, stages with briefs, kit, templates.
  4. The agent runs the cold-start test on the result.
- **Result:** a workspace she can open and understand. Each stage's brief names its inputs, outputs and gate.
- **Requirements:** R1.01, R1.02, R1.03, R1.05, R1.08

## UC-02: Run a flow with a gate at every stage

- **Persona:** P1 Maya
- **Trigger:** "Run this week's report."
- **Steps:**
  1. A run folder is created, recording the inputs and their hashes.
  2. Each stage reads only its brief, its kit and its inputs, then writes its output.
  3. Each gate writes a verdict; a `fail` stops the run at that stage.
  4. She reviews or edits an output and reruns from that stage.
- **Result:** a deliverable, plus a run folder showing what was used and what passed.
- **Requirements:** R1.05, R6.02, R6.03

## UC-03: Bring an existing folder into folderflow

- **Persona:** P2 Dev, or P1 Maya
- **Trigger:** "Organise this messy client folder" or "Organise this repo so agents can work in it."
- **Steps:**
  1. The agent stops until a backup or commit is named. A plain copy of the folder counts.
  2. It lists every file and what refers to it, without moving anything. Protected files, such as footage, photos and editing projects, are marked to stay where they are.
  3. It shows the move list: where each file would go, any name collisions, and how to restore.
  4. After approval it copies, verifies, then removes, and runs the checks. Every link must lead to the same item as before.
- **Result:** the same content in a folderflow layout, nothing lost, and every link still leading where it did.
- **Requirements:** R1.06, R1.07, R1.08, R1.11, R3.01, R10.04, R10.09

## UC-04: Check a workspace in CI

- **Persona:** P2 Dev
- **Trigger:** a pull request changes the workspace.
- **Steps:** CI runs the link checker and the rule validator. Each exits non-zero on any finding, or when it can't check anything.
- **Result:** structural mistakes are caught before merge, with a list of findings.
- **Requirements:** R2.01, R2.02, R2.04, R2.07, R3.01–R3.03, R6.01

## UC-05: Build a sourcebook with checked quotes

- **Persona:** P3 Ana
- **Trigger:** "Turn these interview transcripts into material for a lecture."
- **Steps:**
  1. A flow extracts quotes into source notes and ideas into idea notes.
  2. The quote check confirms that every quote appears, in order, in its cited source. Malformed citations are rejected.
  3. A listing is generated for each collection.
- **Result:** notes the lecture can be built from, with no invented or altered quotes, in any language.
- **Requirements:** R2.06, R4.01, R5.01–R5.03

## UC-06: See where every flow stands

- **Persona:** P1 Maya, P2 Dev
- **Trigger:** "What's done and what's waiting?"
- **Steps:** a status tool reads stage outputs and verdicts, and changes nothing.
- **Result:** one report: per flow, which stages passed, failed, or haven't run.
- **Requirements:** R6.02

## UC-07: Grow a collection past its budget

- **Persona:** P3 Ana, P1 Maya
- **Trigger:** a collection reaches hundreds of notes.
- **Steps:**
  1. The listing generator reports that the listing is over budget.
  2. An opt-in split option is available; it stays off by default until measured.
  3. Stale generated files are removed, and hand-written files are only reported.
- **Result:** the agent's reading stays within budget, and nothing hand-written is lost.
- **Requirements:** R4.01–R4.03

## UC-08: Contribute a feature to folderflow

- **Persona:** P4 Sam
- **Trigger:** Sam wants a new check in the validator.
- **Steps:**
  1. Open an issue with the feature form.
  2. Once triaged and accepted, it becomes a requirement and an FSD section.
  3. Sam builds it on a branch, alone or with an AI agent that has read `AGENTS.md`, then reads every line and signs it off.
  4. Sam opens a PR using the template, with tests and docs, and says which AI tools helped.
  5. Review and CI pass.
- **Result:** a merged change traceable from issue to requirement to test to release.
- **Requirements:** R9.02–R9.07, R9.14, R9.15

## UC-09: Find clients and run outreach

- **Persona:** P1 Maya
- **Trigger:** "Here's my list of 40 studios. Who should I contact this week? Draft it."
- **Setup (once):** the `client-outreach` preset: one note per lead or client with a status line (stage, last contact, next step), plus a kit holding her offer, her voice and any rules ("never mention pricing in a first message"). The preset also names the outside rules to check first, such as the law on marketing email where she works.
- **Steps:**
  1. A run folder is created, recording which notes and kit files were used. The listing, sorted by next date, shows who is due.
  2. **Find:** new leads come from lists she provides, one note each. The agent doesn't scrape websites for them.
  3. **Qualify:** the agent puts each lead's facts next to her criteria. She decides who fits; nobody gets a score.
  4. **Draft:** one personal message for each person due one, following the kit.
  5. **Review gate:** she approves, edits or skips each draft. Nothing moves on without her.
  6. **Follow up:** approved drafts are saved for her to send. Once she says what went out, each status line gets its new stage and next step.
- **Result:** a folder of reviewed drafts, and notes that always say who to contact next. folderflow never sends anything; sending stays with her and her email tool.
- **Privacy:** client notes are personal data. They stay in her own files, and the docs recommend keeping them out of public repositories. Her agent still sends what it reads to its model provider.
- **Requirements:** R1.01, R1.03, R1.04, R1.05, R4.04, R6.02, R6.03, R10.01, R10.07, R10.08, R10.13

## UC-10: Repurpose one piece of content

- **Persona:** P1 Maya, P3 Ana
- **Trigger:** "Turn this week's podcast into a blog post, a newsletter and five social posts."
- **Steps:**
  1. The transcript goes in as a source note.
  2. A flow extracts key points and quotes.
  3. The quote check confirms that every quote matches the transcript word for word.
  4. One stage per format drafts in the kit's voice, each with its own gate.
- **Result:** several drafts from one source, with no invented quotes, each reviewed before use.
- **Requirements:** R1.03, R1.05, R5.01, R5.02, R6.03

## UC-11: Start from a preset

- **Persona:** P1 Maya, P3 Ana, P5 Kai
- **Trigger:** "Set me up to plan my YouTube videos."
- **Steps:**
  1. The agent names the preset that fits and what it sets up. If none fits, it designs a workspace instead ([UC-01](#uc-01-design-a-new-workspace-from-a-described-process)).
  2. It copies the preset into a folder the person chooses and asks a few questions, such as their voice, their rules and where their files are.
  3. It fills the kit with the answers and shows what it set up.
  4. It says which checks ran, and which didn't because Python isn't installed.
  5. It ends with the exact sentence to say next time.
- **Result:** a workspace ready for its first run, with no terminal, git or code.
- **Requirements:** R10.01, R10.02, R10.05, R10.06, R10.09

## UC-12: Plan and prep a video

- **Persona:** P5 Kai
- **Trigger:** "Plan and prep this week's video."
- **Setup (once):** the `video` preset, with a kit holding the channel's voice, title rules, caption style and publishing checklist. Footage stays in its own folder.
- **Steps:**
  1. **Idea and script:** the agent drafts both from Kai's notes. Kai edits or approves them, then films.
  2. **Clip notes:** the agent writes down what each clip holds, from its transcript and Kai's own notes.
  3. **Edit plan:** an ordered list of clips, cuts and on-screen text for Kai to follow in the editing app.
  4. **Publish:** titles, a description, captions and a checklist. Kai uploads.
- **Result:** one run folder per video with its script, clip notes, edit plan and publishing text, each approved by Kai.
- **Limits:** folderflow doesn't cut footage. It never moves, renames or converts footage or editing projects, because editing apps expect imported files to stay where they are [[OpenShot]](../research/citations.md#openshot).
- **Requirements:** R1.03, R1.05, R6.03, R10.01, R10.04, R10.10

## UC-13: Turn papers into a review

- **Persona:** P3 Ana
- **Trigger:** "Turn these papers into a literature review I can defend."
- **Setup (once):** the `research` preset, with a kit holding the question, what counts as in or out, and the citation style.
- **Steps:**
  1. **Search:** she gathers the papers. Each becomes a source note that says where it was found.
  2. **Screen:** the agent suggests in or out for each paper, with a reason. Ana decides, and the reason is kept.
  3. **Extract:** exact quotes go into the source notes, and the quote check confirms them word for word. Findings get their own notes.
  4. **Write:** a draft in which every claim points to a finding, and every finding to its sources.
- **Result:** a draft she can defend claim by claim, plus a list of what was left out and why, which a PRISMA flow diagram also asks for [[PRISMA]](../research/citations.md#prisma).
- **Requirements:** R1.05, R4.01, R5.01–R5.03, R6.03, R10.01

## UC-14: Propose a preset

- **Persona:** P4 Sam, or anyone who knows a field
- **Trigger:** "There's nothing here for furniture restorers."
- **Steps:**
  1. Open the preset form: who it's for, the steps, where a person checks the work, a published source for those steps, and any outside rules that apply.
  2. The maintainer goes through the written checklist, including what presets never do (R10.07).
  3. If it's accepted, it's built and reviewed by a named person. Someone from the field tries it, or it says nobody has yet.
- **Result:** a new preset, or a clear reason why not.
- **Requirements:** R9.04, R9.05, R10.03, R10.07, R10.11, R10.13
