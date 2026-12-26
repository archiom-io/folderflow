---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-26
---

# Definition of done

A change is done when everything on its list is true. The checklist in the pull request is the short version of this page.

## Every change

- [ ] It does what the issue asks, and nothing else.
- [ ] A person has read every line and can explain it.
- [ ] That person signed off every commit.
- [ ] The title follows the [commit format](git-workflow.md#commits).
- [ ] The documents that describe what changed are updated in the same pull request.
- [ ] If users will notice, [the changelog](versioning-and-release.md#changelog) has a line.
- [ ] If it finishes a batch or reaches a milestone, [the roadmap](../product/roadmap.md#where-we-are) says so.
- [ ] Everything in it is original, or allowed by its license and credited.
- [ ] All checks pass, and a maintainer has approved it.

## A document, too

- [ ] Every link works, and you've looked at the page on GitHub.
- [ ] Every claim has a [citation](../research/citations.md) that you opened.
- [ ] `last-reviewed` in the front matter has today's date.

## Code, too

- [ ] It has tests: one case that passes and one that fails for every check.
- [ ] It works on Linux, macOS and Windows, and on every supported Python version.
- [ ] It keeps [every promise our tools make](coding-standard.md#what-every-tool-promises).

## A bug fix, too

- [ ] A test fails without the fix and passes with it.

## A feature, too

- [ ] It has a requirement, and a spec that was approved before the code was written (R9.02).
- [ ] Every statement in the spec has a test, and [traceability](../requirements/traceability.md) shows no gap.
- [ ] A user page explains it.

## A preset, too

- [ ] It meets the [preset checklist](../contributing/feature-lifecycle.md#presets).

Something on the list doesn't fit your change? Say so in the pull request, and why. Don't tick a box that isn't true.
