---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-23
---

# Code review

What reviewers look at, in which order, and how to ask for changes. It goes for documents as much as for code.

## Before you ask for a review

Read your own change on GitHub, line by line, as if someone else had written it. Most small mistakes show up there.

## What reviewers look at

In this order. If something near the top is wrong, say so and stop: polishing the rest would waste everyone's time.

1. **Is it the right change?** It solves the problem in the issue, and only that. A new feature has a requirement and an approved spec.
2. **Is it safe?** It keeps [every promise our tools make](coding-standard.md#what-every-tool-promises), and follows the [security practices](security-practices.md).
3. **Is it correct?** Try it. Think of empty folders, odd file names and other languages.
4. **Is it proven?** The tests would fail without the change, and claims match their sources.
5. **Is it clear?** Names, messages and docs make sense to someone new.
6. **May we use it?** It's original, or its license allows it and it gives credit.
7. **Does a person stand behind it?** The commits are signed off, the pull request says which AI tools helped, and the author can answer questions about it.

The [definition of done](definition-of-done.md) is the full list.

## Writing a comment

- **Say what's wrong, why it matters, and what would fix it.**
- **Say whether it blocks the merge.** Start with **Must:** if it does, and **Idea:** if the author may ignore it.
- **Ask when you aren't sure.** "What happens if the folder is empty?" beats a wrong correction.
- **Talk about the change, never about the person.**
- **Say what's good**, too.
- **Making the same comment twice?** Turn it into a check. If a script can't check it, add it to a standard.

## Who approves

| Change | Needs |
|---|---|
| Any change | One maintainer. GitHub asks the right one by itself |
| An approved document or a standard | The lead maintainer |
| A preset | A named person who has reviewed it (R10.03), and a maintainer |

**An AI review can help, but it never counts as an approval.**

## When it gets stuck

- **Nothing from us for two weeks?** Leave a comment on the pull request.
- **Nothing from the author for a month?** We close the pull request, with thanks. It can be opened again any time.
- **You two can't agree?** The lead maintainer decides, and writes down why. See [GOVERNANCE.md](../../GOVERNANCE.md).
