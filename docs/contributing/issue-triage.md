---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-23
---

# Issue triage

What happens to an issue after you open it: how we sort it, what the labels mean, and when we close it.

## Once a week

A maintainer goes through every issue marked `needs-triage`, and asks in this order:

1. **Is it a security problem?** It leaves public view, and we carry on in private as [SECURITY.md](../../SECURITY.md) describes.
2. **Do we have it already?** We link the older issue, and close this one as `duplicate`.
3. **Do we understand it?** If not, we ask one clear question and add `needs-info`.
4. **Is it something folderflow should do?** Yes: `accepted`, with the release it's planned for. No: `wontfix`, with the reason.

Then `needs-triage` comes off.

## Labels

| Label | Means |
|---|---|
| `bug` | Something doesn't work the way the docs say |
| `enhancement` | An idea for a feature |
| `documentation` | The docs are wrong, missing or unclear |
| `preset` | An idea for a ready-made workspace, or a problem with one |
| `needs-triage` | Nobody has looked at it yet. The forms add this one |
| `needs-info` | We asked a question, and we're waiting for the answer |
| `accepted` | We want it. For a feature, the next step is a requirement |
| `good first issue` | Small and well described. A good place to start |
| `help wanted` | We want it, and nobody is working on it |
| `duplicate` | There's an older issue about the same thing |
| `wontfix` | We decided against it. The last comment says why |

## What comes first

We don't use priority labels. This is the order:

1. Anything that could lose or damage someone's files, and anything about security.
2. Bugs in the latest release.
3. What the next release needs: requirements marked *must*, then *should*.
4. Everything else, starting with what most people ask for.

## Saying no

A "no" always comes with its reason. These are the usual ones:

- It's on the list of [things folderflow doesn't do](../product/prd.md#2-goals-and-non-goals).
- It would tie the skill to one AI vendor.
- It would add more upkeep than one maintainer can promise.
- Something we already have solves it.

Think we got it wrong? Say so in the issue. A new argument or a new example can change the answer.

## Closing an issue

- **It's fixed:** the pull request closes it.
- **No answer to our question for a month:** we close it. Answer any time, and we open it again.
- **We said no:** we close it right after giving the reason.

## Want to work on one?

Leave a comment, so that nobody else starts on the same thing. If it stays quiet for a month, someone else may take it.
