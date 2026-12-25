# Changelog

What changed in each version, for the people who use folderflow.

The format follows [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), and version numbers follow [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html). How we write entries: [versioning and release](docs/engineering/versioning-and-release.md#changelog).

## [Unreleased]

Nothing has been released yet.

### Added

- Product documents, from the vision to the requirements, with plans for 21 presets ([#1](https://github.com/archiom-io/folderflow/issues/1), [#3](https://github.com/archiom-io/folderflow/issues/3)).
- Contribution guide, code of conduct, security policy, issue forms and engineering standards, plus an `AGENTS.md` that AI agents read by themselves ([#2](https://github.com/archiom-io/folderflow/issues/2)).
- Specs for v0.1.0: eight file formats, seven functional specs, the command-line rules, a test plan, the architecture, and decision records with the reasons.
- Link checker, `check_links.py`: finds links that lead nowhere in a folder of Markdown files, and stages that read what isn't there yet. It needs only Python, and never uses the internet. How to use it: [link checker](docs/user/reference/check-links.md).
- The skill itself. It sets up a workspace from a preset or from your own description, runs the work stage by stage, and brings in an old folder without losing files. Of its checks, only the link checker is a tool so far. The agent does the others by hand, and says so.
- The first three presets: `video`, `client-outreach` and `research`. What each one does: [presets](docs/user/reference/presets.md). Nobody from these fields has tried them yet.
- Automatic checks on every pull request: the tests, the code's style, the skill's format, and the titles and sign-offs of all commits. One command runs them all on your own computer, in Docker, with Python 3.11 to 3.15 ([#7](https://github.com/archiom-io/folderflow/issues/7)).

[Unreleased]: https://github.com/archiom-io/folderflow/commits/main
