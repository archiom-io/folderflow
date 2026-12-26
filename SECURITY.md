# Security policy

## Report a problem privately

**Please don't open a public issue for a security problem.**

1. Open the repository's [security advisories](https://github.com/archiom-io/folderflow/security/advisories) and select **Report a vulnerability**. Only you and the maintainers can see the report.
2. If you don't see that button, or don't use GitHub, email [support@archiom.io](mailto:support@archiom.io) with "Security" in the subject.

Tell us:

- what can go wrong, and for whom;
- the version or commit, your operating system and the agent you used;
- how to make it happen, with the smallest example folder you can put together. Please take real names and private files out of it.

## What happens next

- We aim to reply within a week.
- We tell you whether we could confirm the problem, and what we plan to do.
- Once a fix is out, we publish what happened and credit you, unless you'd rather not be named.

Please give us time to fix it before you publish it.

## Which versions get fixes

Nothing has been released yet. From v0.1.0 on, fixes go into the newest version only.

## What counts as a security problem

folderflow's tools will make promises about your files. Breaking one of them is a security problem:

- a tool reads, lists or writes something outside the workspace folder, including through a symbolic link;
- a tool makes a network request;
- a tool deletes or overwrites a file it didn't generate;
- a file moves before you've approved the move list, or a protected file moves at all;
- text we ship, such as the skill or a preset, makes an agent do something harmful;
- there's a way into the project itself, through its workflows, releases or dependencies.

The promises come from requirements R1.06, R2.08, R4.03 and R10.04 in [requirements](docs/requirements/requirements.md), and from [PRD § 7](docs/product/prd.md#7-non-functional-requirements). Not every tool is built yet. We'll hold the ones that follow to the same list.

**Something else?** A wrong answer, a weak draft or a crash is a bug: use the [bug form](https://github.com/archiom-io/folderflow/issues/new/choose). A security problem in the AI agent itself goes to the company that makes it.

How we protect the project: [security practices](docs/engineering/security-practices.md).
