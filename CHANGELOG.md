# Changelog

What changed in each version, for the people who use folderflow.

The format follows [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), and version numbers follow [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html). How we write entries: [versioning and release](docs/engineering/versioning-and-release.md#changelog).

## [Unreleased]

The test version `v0.1.0-alpha.1` has all of this, except what's under "Fixed".

### Added

- One ZIP with the skill, to upload in an agent app or to unpack on your computer, and [install steps](docs/user/how-to/install.md).
- Product documents, from the vision to the requirements, with plans for 21 presets ([#1](https://github.com/archiom-io/folderflow/issues/1), [#3](https://github.com/archiom-io/folderflow/issues/3)).
- Contribution guide, code of conduct, security policy, issue forms and engineering standards, plus an `AGENTS.md` that AI agents read by themselves ([#2](https://github.com/archiom-io/folderflow/issues/2)).
- Specs for v0.1.0: eight file formats, seven functional specs, the command-line rules, a test plan, the architecture, and decision records with the reasons.
- Link checker, `check_links.py`: finds links that lead nowhere in a folder of Markdown files, and stages that read what isn't there yet. It needs only Python, and never uses the internet. How to use it: [link checker](docs/user/reference/check-links.md).
- Listing generator, `build_listing.py`: makes a table of the notes in a folder, sorted by a field you choose, and says when it's out of date. It never touches a list that you wrote or edited yourself. How to use it: [listing generator](docs/user/reference/build-listing.md).
- Quote check, `verify_quotes.py`: finds quotes that don't stand word for word in the source they name, in any language. How to use it: [quote check](docs/user/reference/verify-quotes.md).
- Rule check, `check.py`: compares a workspace with folderflow's rules, from the entry file to the verdicts of every run. While you bring in an old folder, it checks the move list before anything moves, and looks for lost files and wrong links afterwards. How to use it: [rule check](docs/user/reference/check.md).
- Runs, `new_run.py` and `status.py`: one makes the folder for a run and records what goes in, the other shows where every run stands and what has changed since. How to use them: [start a run](docs/user/reference/new-run.md) and [run status](docs/user/reference/status.md).
- The skill itself. It sets up a workspace from a preset or from your own description, runs the work stage by stage, and brings in an old folder without losing files. Tools check links, quotes and the rules, make listings, and keep track of runs. Without Python, the agent checks by hand what it can, and says what it couldn't check.
- The first three presets: `video`, `client-outreach` and `research`. What each one does: [presets](docs/user/reference/presets.md). Nobody from these fields has tried them yet.
- Automatic checks on every pull request: the tests, the code's style, the skill's format, and the titles and sign-offs of all commits. One command runs them all on your own computer, in Docker, with Python 3.11 to 3.15 ([#7](https://github.com/archiom-io/folderflow/issues/7)).

### Fixed

- At a gate, the agent asks again about a line that your answer left open, and the stage waits instead of failing. The `video` preset now asks whether the video shows what its title promises.

[Unreleased]: https://github.com/archiom-io/folderflow/commits/main
