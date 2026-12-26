---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-25
---

# Adding a preset

How to make a ready-made workspace for a kind of work that you know. You don't have to write code. Knowing the work matters more.

**Not sure yet?** Fill in the [preset form](https://github.com/archiom-io/folderflow/issues/new?template=04-preset.yml) and stop there. Someone else can build it.

## Before you start

- The preset has an accepted issue. If it isn't [planned](../product/prd.md#presets) yet, start with the form.
- You've read what a preset [never does](feature-lifecycle.md#presets): it judges nobody, gives no legal, medical, tax or investment advice, and sends nothing.
- You have a published source that says how the field does this work, and you've opened it.

## Build it

1. **Do the work once on paper.** Write down the steps, and mark every place where you stop to look. Those places are the ends of your stages.
2. **Choose the layout.** The same steps with new input: a flow. The same people or things: a registry. Sources and what they say: a sourcebook.
3. **Make the folder** `skills/folderflow/assets/presets/your-preset/`. The [preset format](../specs/formats/preset.md) shows what goes in it. The `video` preset is the simplest one to look at.
4. **Write `preset.md`.** Ask at most seven questions, and only those that change something in the workspace.
5. **Write the kit,** one file for each subject. A line that starts with `Fill in:` says what the agent puts there, and from which question.
6. **Write a brief for each stage,** in the [brief format](../specs/formats/brief.md). Each ends at a gate with at least one thing that's either true or not.
7. **Write `entry.md`,** in the [entry file format](../specs/formats/entry-file.md). If the workspace holds other people's data, it needs the "Private data" part.
8. **Name your sources** in [citations](../research/citations.md).

All files of a preset together have to fit the [size budget](../decisions/0005-size-budgets.md) of 32 KB. The first three take about a third of that.

## Add it to the rest

- One line with a link in `skills/folderflow/SKILL.md`.
- Its name and layout in `LAYOUTS`, in `tests/test_presets.py`. The tests then check it like the others.
- A part on the page about [presets](../user/reference/presets.md).
- A line in the [changelog](../../CHANGELOG.md).

Never done this before? Say so in the issue, and ask for help with this part.

## Try it

1. Run the tests, as in [testing standard](../engineering/testing-standard.md#running-the-checks-yourself).
2. Ask an agent that has never seen your preset to set it up and do one run. Watch where it asks or guesses, and make those places clearer.
3. Ask someone who does this work to try it. Until they have, `tried-by` says `nobody yet`.

`reviewed-by` and `reviewed-on` stay `nobody yet` and `not yet` until a person has read all of it. Never fill them in for someone else. A preset without a review isn't released.

Then go through the [preset checklist](feature-lifecycle.md#presets), and open a pull request as in [your first contribution](first-contribution.md).
