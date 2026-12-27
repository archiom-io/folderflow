---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-27
---

# Versioning and release

What our version numbers mean, how the changelog works, and how a release is made.

## Version numbers

We follow [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html): `major.minor.patch` [[SemVer]](../research/citations.md#semver).

The number tells people whether an update can break something they rely on. In folderflow, that means:

- the names of the tools, their flags, exit codes and JSON output;
- the formats of the files in a workspace;
- the names of the presets.

| The change | 0.1.0 becomes | 1.0.0 becomes |
|---|---|---|
| Breaks something people rely on | 0.2.0 | 2.0.0 |
| Adds something | 0.2.0 | 1.1.0 |
| Fixes something | 0.1.1 | 1.0.1 |

Below 1.0.0, Semantic Versioning lets anything change at any time. We still say so in the changelog when an update breaks something, and explain what to do.

Test versions carry a suffix, such as `0.1.0-alpha.1`. On GitHub they're marked as a pre-release. Their changes stay under `[Unreleased]` in the changelog until the real version is out.

## Changelog

[CHANGELOG.md](../../CHANGELOG.md) is for the people who use folderflow. It follows [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/) [[source]](../research/citations.md#keep-a-changelog).

- **Add your line in the same pull request**, under `[Unreleased]`, if users will notice the change.
- **Pick the right heading:** Added, Changed, Deprecated, Removed, Fixed or Security.
- **Write what changes for the reader**, not what you did to the code. "Links inside headings are now checked", not "refactored the parser".
- **Start a breaking change with "Breaking:"**, and say what to do about it.
- **End with the issue or pull request number.**

## Making a release

Only a maintainer does this. No workflow is involved: [ADR-0012](../decisions/0012-build-releases-by-hand.md) says why.

1. **Check the scope.** Every requirement planned for this version is met, and [traceability](../requirements/traceability.md) shows no gap.
2. **Prepare.** On a `release/v0.1.0` branch, set the version number in `skills/folderflow/scripts/_common.py` and `skills/folderflow/SKILL.md`, and move the `[Unreleased]` lines under the new version with its date.
3. **Go through the release checklist** below.
4. **Merge** the pull request, and build the ZIP from that commit on `main`: `python3 tools/build_zip.py`. Unpack it once and look inside.
5. **Publish.** Make a draft release on GitHub with the tag `v0.1.0`, the changelog section and the ZIP, and publish it when everything is there. The setting for immutable releases has to be on, because then nobody can swap the files later [[Immutable releases]](../research/citations.md#immutable-releases).
6. **Try it as a user would.** Download the ZIP, install it in an agent and set up one preset. Announce it after that works.

### Release checklist

- [ ] The tests pass on the release branch: in Docker, and on [a Mac and a Windows computer](testing-standard.md#testing-on-macos-and-windows).
- [ ] Every check that needs a person has been done: [success metrics](../product/success-metrics.md) SM-08, SM-13, SM-14 and SM-16.
- [ ] Every preset names its sources and its reviewer. Those nobody from the field has tried say so (R10.03).
- [ ] The originality check passes (R8.05).
- [ ] The pages about other companies' apps in [citations](../research/citations.md#agent-apps-and-platforms) have been read again.
- [ ] The credits are right in `NOTICE`, `CITATION.cff` and the README (R9.13).

## When a release turns out bad

We never change a version that's already out, because Semantic Versioning forbids it. We publish a new one with the fix, and mark the bad one `[YANKED]` in the changelog.
