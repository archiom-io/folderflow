---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-24
---

# Docs standard

How we write, so that someone in a hurry, or reading in their second language, understands it the first time.

It applies to every document here, and to the text the skill, the presets and the tools show people.

## Write it plainly

- **Start with what the reader came for.** Background comes after, or behind a link.
- **Short sentences and everyday words.** One idea per paragraph.
- **"You" is the reader, "we" is the project.**
- **Use the [glossary's](../product/glossary.md) words**, and only with the meaning they have there.
- **Be exact.** "Stops with exit code 1", not "doesn't work properly".
- **Say what exists today**, and mark what's only planned. We don't promise.
- **Leave out "simply" and "obviously".** They only help people who weren't stuck.
- **British spelling**, such as *organise* and *behaviour*. Names and code keep theirs. One exception: we write *license*, like the file.

## Back up every claim

A claim about research, a standard, a law, a product or a number needs an entry in [citations](../research/citations.md) (R8.04).

1. **Open the source yourself** and find the place that says it. Never cite from memory, or because an AI agent said so.
2. **Claim no more than it says.** "In one benchmark of 87 tasks" is honest. "Research shows" rarely is.
3. **Add the date you checked it** if the page changes often, such as a help page.
4. **No source?** Call it an assumption, or leave it out.

## One fact, one place

Write a fact once, and link to it from everywhere else. The [documentation map](../README.md#when-documents-disagree) says which document wins when two disagree.

## How a page is built

- **Front matter first**, for every page in `docs/`. The fields are in the [documentation map](../README.md#front-matter).
- **One title**, then a sentence or two that say what the page is for.
- **Headings say what's in the section**, in sentence case.
- **Numbered lists for steps, tables for comparing, bullets for the rest.**
- **Links are relative** inside this repo, and their text says where they lead. Never "click here".
- **One paragraph, one line.** Don't wrap lines by hand, so that a review shows what really changed.
- **Code blocks name their language.** Commands can be copied as they are, with no `$` in front.
- **Images have alt text**, and nothing is said only in an image.
- **Look at the page on GitHub** before you ask for a review. Its Markdown has no definition lists, for example, so we end a term with a backslash to start a new line.

## User docs

User docs live in `docs/user/` and follow [Diátaxis](https://diataxis.fr/), which sorts pages by what the reader needs [[Diátaxis]](../research/citations.md#diataxis).

| Type | The reader wants to | It reads like |
|---|---|---|
| Tutorial | learn by doing | a lesson that always works |
| How-to guide | get one thing done | a recipe |
| Reference | look something up | a dictionary |
| Explanation | understand why | a conversation |

Each page is one type and says so in its front matter (R9.10). If a page wants to be two, make two pages. Start from the [user page template](../templates/user-doc-template.md).

**Maya, Ana and Kai never open a terminal** ([personas](../product/personas.md)). A page for them has no step that needs one.

## Examples

Make people and companies up, and use `example.com` for addresses. Never paste a real client's name, message or file, even with permission.

## What checks what

| Rule | Checked by |
|---|---|
| Links to our own files and sections work | Our [link checker](../user/reference/check-links.md), in CI. Links to web pages are up to whoever writes the page |
| Front matter, and the type of a user page | A test, in CI |
| Claims match their sources, plain words, one fact in one place | Reviewers. A script can see that a citation is there, but not that it's right |
