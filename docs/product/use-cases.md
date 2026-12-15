---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-15
---

# Use cases

Each use case names its persona ([personas](personas.md)), what starts it, the steps and the result. It also lists the requirements it depends on ([requirements](../requirements/requirements.md)).

## UC-01: Design a new workspace from a described process

- **Persona:** P1 Maya
- **Trigger:** "Set up a workspace for my weekly client report."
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
  1. The agent stops until a backup or commit is named.
  2. It lists every file and what refers to it, without moving anything.
  3. It proposes a target layout and a migration map, including any case-insensitive name collisions and how to restore.
  4. After approval it copies, verifies, then removes, and runs the checks.
- **Result:** the same content in a folderflow layout, nothing lost, every link still resolving.
- **Requirements:** R1.06, R1.07, R1.08, R3.01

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
  3. Sam opens a PR using the template, with tests and docs.
  4. Review and CI pass.
- **Result:** a merged change traceable from issue to requirement to test to release.
- **Requirements:** R9.02–R9.07

## UC-09: Run client outreach

- **Persona:** P1 Maya
- **Trigger:** "Run this week's outreach."
- **Setup (once):** a registry of clients, one note each with a status line (last contact, next step), plus a kit holding her voice, her offer and any rules ("never mention pricing in a first message").
- **Steps:**
  1. A run folder is created, recording which client notes and kit files were used.
  2. **Research:** for each client due a message, the agent collects what's new from the files she provided.
  3. **Draft:** one personal message per client, following the kit.
  4. **Review gate:** she approves, edits or skips each draft. Nothing moves on without her.
  5. Approved drafts are saved, ready for her to send, and each client's status line is updated.
- **Result:** a folder of reviewed drafts and up-to-date client notes. folderflow never sends anything; sending stays with her and her email tool.
- **Privacy:** client notes are personal data. They stay in her own files, and the docs recommend keeping them out of public repositories. Her agent still sends what it reads to its model provider.
- **Requirements:** R1.01, R1.03, R1.04, R1.05, R6.02, R6.03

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
