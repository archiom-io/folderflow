---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-24
---

# Citations

Every outside source a folderflow document relies on. Documents link to an entry here instead of repeating the reference. Paper details come from arXiv's own metadata; specifications and standards link to their official pages.

**Rule for contributors:** a claim about research, a standard or a platform needs an entry here. A claim we can't source is labelled as an assumption, or left out.

## Papers

<a id="1"></a>
**[1]** Jake Van Clief and David McDermott. *Interpretable Context Methodology: Folder Structure as Agentic Architecture.* arXiv:2603.16021, 2026. <https://arxiv.org/abs/2603.16021>\
*Used for:* the folder-as-workflow approach and its stated limits (sequential stages, a person decides at branches, local-first, not for real-time multi-agent work); observability without traceability; 2,000 to 8,000 tokens for one stage, against more than 40,000 for one large prompt; evidence from practitioner reports on a single model family.

<a id="2"></a>
**[2]** Daniel Jaroslawicz, Brendan Whiting, Parth Shah and Karime Maamari. *How Many Instructions Can LLMs Follow at Once?* arXiv:2507.11538, 2025. <https://arxiv.org/abs/2507.11538>\
*Used for:* instruction-following falls as instruction count grows; the best of 20 models followed about 68% of 500 instructions.

<a id="3"></a>
**[3]** Worawalan Chatlatanagulchai et al. *Agent READMEs: An Empirical Study of Context Files for Agentic Coding.* arXiv:2511.12884, 2025. <https://arxiv.org/abs/2511.12884>\
*Used for:* how agent context files are written and maintained in practice, from 2,303 files in 1,925 repositories.

<a id="4"></a>
**[4]** Qizheng Zhang et al. *Agentic Context Engineering: Evolving Contexts for Self-Improving Language Models.* arXiv:2510.04618, 2025. <https://arxiv.org/abs/2510.04618>\
*Used for:* contexts that evolve from execution feedback beat strong baselines (+10.6% on agent benchmarks, +8.6% on finance).

<a id="5"></a>
**[5]** Thibaud Gloaguen et al. *Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents?* arXiv:2602.11988, 2026. <https://arxiv.org/abs/2602.11988>\
*Used for:* context files raised inference cost by over 20%; model-generated files brought no significant change in success; developer-written files did better than model-generated ones.

<a id="6"></a>
**[6]** Jai Lal Lulla et al. *On the Impact of AGENTS.md Files on the Efficiency of AI Coding Agents.* arXiv:2601.20404, 2026. <https://arxiv.org/abs/2601.20404>\
*Used for:* `AGENTS.md` files linked to 28.64% lower median runtime and 16.58% fewer median output tokens (10 repositories, 124 pull requests).

<a id="7"></a>
**[7]** Yifeng He, Yinzhe Zhao, Jicheng Wang and Hao Chen. *Is Progressive Disclosure All You Need for Long-Context Agents?* arXiv:2607.17598, 2026. <https://arxiv.org/abs/2607.17598>\
*Used for:* flat, one-level disclosure performed best; a second routing level did not help and sometimes hurt accuracy; routing pays off once there's too much material to find your way by reading.

<a id="8"></a>
**[8]** Xiangyi Li et al. *SkillsBench: Benchmarking How Well Agent Skills Work Across Diverse Tasks.* arXiv:2602.12670, 2026. <https://arxiv.org/abs/2602.12670>\
*Used for:* curated skills raised scores by 28.8 points in natural science, 24.1 in media and content production (only 5 of the 87 tasks) and 11.6 in software engineering; skills that models wrote for themselves scored below having none; short skills beat exhaustive ones; half of the 767,425 `SKILL.md` files it measured were smaller than 4.8 KB.

## Specifications and standards

<a id="agent-skills"></a>
**[Agent Skills]** Agent Skills specification. <https://agentskills.io/specification>\
*Used for:* `SKILL.md` recommended under 500 lines and 5,000 tokens, with references one level deep; a skill's `name` matches its folder, and its `description` has at most 1,024 characters; script language depends on the agent, with Python, Bash and JavaScript named as common.

<a id="agent-skills-validator"></a>
**[Agent Skills validator]** Agent Skills repository. *skills-ref.* <https://github.com/agentskills/agentskills/tree/main/skills-ref>\
*Used for:* the program that checks whether a skill follows the format. Its authors offer it as a demonstration, not for production. Someone else published the package with that name on PyPI, and the authors [have no control over it](https://github.com/agentskills/agentskills/issues/355) (checked 2026-12-24).

<a id="agent-skills-clients"></a>
**[Agent Skills clients]** Agent Skills, Client Showcase: products that support the format. <https://agentskills.io/clients>\
*Used for:* Claude, Claude Code, ChatGPT & Codex, Cursor, OpenCode, Hermes Agent and OpenClaw support Agent Skills (checked 2026-12-23). The page still uses the old name: Cursor is now [Grok Build](#cursor-renamed).

<a id="antigravity-skills"></a>
**[Antigravity]** Google Antigravity documentation, Agent skills. <https://antigravity.google/docs/skills>\
*Used for:* Antigravity supports skills as folders with a `SKILL.md`, loaded from `.agents/skills/` in the workspace or a global folder (checked 2026-12-27). In your home folder, the app reads `.agents/skills/` for all projects.

<a id="agents-md"></a>
**[AGENTS.md]** AGENTS.md, an open format for guiding coding agents. <https://agents.md/>\
*Used for:* `AGENTS.md` as the vendor-neutral entry file name.

<a id="semver"></a>
**[SemVer]** Semantic Versioning 2.0.0. <https://semver.org/spec/v2.0.0.html>\
*Used for:* version numbers; while the version is 0.y.z, anything may change.

<a id="python-versions"></a>
**[Python versions]** Status of Python versions, Python Developer's Guide. <https://devguide.python.org/versions/>\
*Used for:* Python 3.10 reached end of life on 2026-10-01, so 3.11 is the oldest version still receiving security fixes.

<a id="citation-file-format"></a>
**[CFF]** Citation File Format 1.2.0. <https://citation-file-format.github.io/>\
*Used for:* the `CITATION.cff` file behind GitHub's "Cite this repository".

<a id="conventional-commits"></a>
**[Conventional Commits]** Conventional Commits 1.0.0. <https://www.conventionalcommits.org/en/v1.0.0/>\
*Used for:* the format of commit titles. It defines `feat` and `fix` and allows other types; our list of types is fixed.

<a id="conventional-branch"></a>
**[Conventional Branch]** Conventional Branch 1.1.0. <https://conventionalbranch.org/>\
*Used for:* branch names, including the prefixes for branches that AI tools create. It puts documentation under `chore/`; our `docs/` is an addition.

<a id="dco"></a>
**[DCO]** Developer Certificate of Origin 1.1. <https://developercertificate.org/>\
*Used for:* what a sign-off certifies, and that the record is public and kept indefinitely, personal details included.

<a id="keep-a-changelog"></a>
**[Keep a Changelog]** Keep a Changelog 1.1.0. <https://keepachangelog.com/en/1.1.0/>\
*Used for:* the changelog's `[Unreleased]` section, its six kinds of change and the `[YANKED]` mark.

<a id="contributor-covenant"></a>
**[Contributor Covenant]** Contributor Covenant 3.0. <https://www.contributor-covenant.org/version/3/0/>\
*Used for:* the text of our code of conduct, which is under CC BY-SA 4.0.

<a id="madr"></a>
**[MADR]** Markdown Architectural Decision Records 4.0.0. <https://adr.github.io/madr/>\
*Used for:* the headings of our decision records.

<a id="diataxis"></a>
**[Diátaxis]** Diátaxis, a framework for documentation. <https://diataxis.fr/>\
*Used for:* the four types of user docs: tutorials, how-to guides, reference and explanation.

<a id="pep-8"></a>
**[PEP 8]** Style Guide for Python Code. <https://peps.python.org/pep-0008/>\
*Used for:* Python style. Teams may use lines of up to 99 characters if comments and docstrings are still wrapped at 72.

<a id="pep-257"></a>
**[PEP 257]** Docstring Conventions. <https://peps.python.org/pep-0257/>\
*Used for:* how docstrings are written.

<a id="pep-686"></a>
**[PEP 686]** Make UTF-8 mode default. <https://peps.python.org/pep-0686/>\
*Used for:* UTF-8 becomes the default text encoding in Python 3.15. Before that, it depends on the computer.

<a id="argparse"></a>
**[argparse]** Python documentation. *argparse.* <https://docs.python.org/3/library/argparse.html>\
*Used for:* a tool that gets wrong arguments prints a message and exits with status code 2.

<a id="docker-containers"></a>
**[Docker containers]** Docker documentation. *What is a container?* <https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-a-container/>\
*Used for:* every container on a machine shares that machine's kernel (checked 2026-12-24).

<a id="pip-groups"></a>
**[pip groups]** pip documentation. *User Guide: Dependency Groups.* <https://pip.pypa.io/en/stable/user_guide/#dependency-groups>\
*Used for:* pip can install a group of tools from `pyproject.toml` since version 25.1.

<a id="asf-licenses"></a>
**[ASF licenses]** Apache Software Foundation. *ASF 3rd Party License Policy.* <https://www.apache.org/legal/resolved.html>\
*Used for:* which licenses fit into a project under Apache-2.0. Category A lists them.

<a id="scorecard"></a>
**[Scorecard]** OpenSSF Scorecard. *Checks.* <https://github.com/ossf/scorecard/blob/main/docs/checks.md>\
*Used for:* the names and meaning of the security checks in our security practices.

<a id="immutable-releases"></a>
**[Immutable releases]** GitHub Docs. *Immutable releases.* <https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases>. Read on 2026-12-27.\
*Used for:* the files and the tag of an immutable release are locked once it's published, and GitHub makes a record of them that can be verified. GitHub's advice is to make a draft, add all files and then publish.

<a id="github-aup"></a>
**[GitHub AUP]** GitHub Acceptable Use Policies. <https://docs.github.com/en/site-policy/acceptable-use-policies/github-acceptable-use-policies>\
*Used for:* promotion in a repository is allowed when it relates to the project; advertising in issues or in other people's repositories is not.

<a id="mit-license"></a>
**[MIT License]** Open Source Initiative. *The MIT License.* <https://opensource.org/license/mit>\
*Used for:* its text says nothing about patents.

<a id="hashlib"></a>
**[hashlib]** Python documentation. *hashlib.* <https://docs.python.org/3/library/hashlib.html>\
*Used for:* since Python 3.11, one function hashes a whole file without loading all of it at once.

<a id="commonmark"></a>
**[CommonMark]** CommonMark 0.31.2. <https://spec.commonmark.org/0.31.2/>\
*Used for:* what counts as a link, a heading and a code block in Markdown.

<a id="gfm"></a>
**[GFM]** GitHub Flavored Markdown. <https://github.github.com/gfm/>\
*Used for:* tables, which CommonMark doesn't have, and how a `|` is written inside one.

<a id="github-writing"></a>
**[GitHub writing guide]** GitHub Docs. *Basic writing and formatting syntax.* <https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax>\
*Used for:* how the address of a heading is made, relative links, anchors of your own, and callouts such as `> [!NOTE]`.

<a id="github-line-links"></a>
**[GitHub line links]** GitHub Docs. *Creating a permanent link to a code snippet.* <https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-a-permanent-link-to-a-code-snippet>\
*Used for:* `#L` and a number at the end of a link names a line. Markdown files need `?plain=1` before it.

<a id="rfc-7111"></a>
**[RFC 7111]** M. Hausenblas, E. Wilde and J. Tennison. *URI Fragment Identifiers for the text/csv Media Type.* 2014. <https://www.rfc-editor.org/rfc/rfc7111>\
*Used for:* `#cell=4,1` names a cell by row and column, both counted from one. Its example counts the heading row.

<a id="uax-14"></a>
**[UAX 14]** Unicode Standard Annex 14. *Unicode Line Breaking Algorithm.* <https://www.unicode.org/reports/tr14/>\
*Used for:* in Thai, Lao, Khmer and Burmese script, finding where a word ends takes knowledge of the language.

<a id="uax-15"></a>
**[UAX 15]** Unicode Standard Annex 15. *Unicode Normalization Forms.* <https://www.unicode.org/reports/tr15/>\
*Used for:* the same letter can be stored in several ways, and what the forms NFC and NFKC do with that.

<a id="uax-29"></a>
**[UAX 29]** Unicode Standard Annex 29. *Unicode Text Segmentation.* <https://www.unicode.org/reports/tr29/>\
*Used for:* finding words in Thai, Lao, Chinese or Japanese needs a dictionary. Some languages don't use spaces at all.

<a id="windows-names"></a>
**[Windows names]** Microsoft Learn. *Naming Files, Paths, and Namespaces.* <https://learn.microsoft.com/en-us/windows/win32/fileio/naming-a-file>\
*Used for:* the characters and names that Windows doesn't allow, and its advice to treat names that differ only in capitals as the same.

<a id="windows-file-times"></a>
**[Windows file times]** Microsoft Learn. *File Times.* <https://learn.microsoft.com/en-us/windows/win32/sysinfo/file-times>\
*Used for:* on FAT, the file system of many USB sticks, the time a file was changed is exact to two seconds only.

<a id="apfs"></a>
**[APFS]** Apple. *Apple File System Guide: Frequently Asked Questions.* <https://developer.apple.com/library/archive/documentation/FileManagement/Conceptual/APFS_Guide/FAQ/FAQ.html>\
*Used for:* a Mac treats capital and small letters as the same by default, and an accent the same however it's stored.

<a id="git-security"></a>
**[git security]** Git documentation. *git, section Security.* <https://git-scm.com/docs/git#_security>\
*Used for:* it isn't safe to run git in a folder whose git settings came from someone you don't trust.

## How people use AI at work

<a id="economic-index"></a>
**[Economic Index]** Anthropic. *Anthropic Economic Index report: Undercurrents.* December 2026. <https://www.anthropic.com/research/economic-index-december-2026-report>\
*Used for:* after computing, the most common tasks in people's work conversations with Claude are office and administrative (12% on average), arts and media (10%) and education (8%).

## Agent apps and platforms

Checked 2026-12-23, unless it says otherwise. These pages change often, so we re-read them before each release.

<a id="claude-skills"></a>
**[Claude skills]** Claude Help Center. *Use skills in Claude.* <https://support.claude.com/en/articles/12512180-use-skills-in-claude>. Read on 2026-12-27.\
*Used for:* skills are available on every Claude plan, including Free, once code execution is switched on. It also names the steps to upload a ZIP.

<a id="claude-skill-zip"></a>
**[Claude skill ZIP]** Claude Help Center. *How to create custom skills.* <https://support.claude.com/en/articles/12512198-how-to-create-custom-skills>. Read on 2026-12-27.\
*Used for:* a skill is packaged as a ZIP with the skill folder at its root.

<a id="cowork"></a>
**[Claude Cowork]** Claude Help Center. *Get started with Claude Cowork.* <https://support.claude.com/en/articles/13345190-get-started-with-claude-cowork>\
*Used for:* available on paid plans; on desktop it can read and write local files; the page doesn't say it reads `AGENTS.md`.

<a id="chatgpt-skills"></a>
**[ChatGPT skills]** OpenAI Help Center. *Skills in ChatGPT.* <https://help.openai.com/en/articles/20001066-skills-in-chatgpt>. Read on 2026-12-27.\
*Used for:* skills are listed for Business, Enterprise, Healthcare and Edu users. Personal plans aren't listed. A skill is uploaded from your computer and scanned first.

<a id="chatgpt-folders"></a>
**[ChatGPT folders]** OpenAI Help Center. *Agentic tools in ChatGPT.* <https://help.openai.com/en/articles/20001275-agentic-tools-in-chatgpt>\
*Used for:* the desktop app can open a local folder; the web and mobile apps can't reach files on your computer; the page doesn't mention `AGENTS.md`.

<a id="python-windows"></a>
**[Python on Windows]** Python documentation. *Using Python on Windows.* <https://docs.python.org/3/using/windows.html>\
*Used for:* Windows doesn't include a supported Python installation.

<a id="python-macos"></a>
**[Python on macOS]** Python documentation. *Using Python on macOS.* <https://docs.python.org/3/using/mac.html>\
*Used for:* the `python3` that comes with Apple's developer tools is usually older and incomplete.

<a id="openshot"></a>
**[OpenShot]** OpenShot Video Editor user guide. *Files.* <https://www.openshot.org/static/files/user-guide/files.html>\
*Used for:* files imported into a video project shouldn't be renamed, deleted or moved. The guide says this applies to other video editing software too.

<a id="role-plugins"></a>
**[Role plugins]** Anthropic. *knowledge-work-plugins.* <https://github.com/anthropics/knowledge-work-plugins>\
*Used for:* published plugins for Claude's own apps already cover sales outreach, and seven of the twelve kinds of work we plan for v0.3.0 and v0.4.0: design, marketing, grants, small-business records, data analysis, customer support and legal review.

<a id="claude-glossary"></a>
**[Claude glossary]** Claude platform documentation. *Glossary.* <https://platform.claude.com/docs/en/about-claude/glossary>\
*Used for:* a token was about 3.5 English characters in earlier Claude models. Newer ones use about 30% more tokens for the same text.

## AI coding tools

Which rules file each tool reads, and where it looks for skills. All checked on 2026-12-23, unless it says otherwise. These pages change often, so we read them again before each release.

<a id="claude-code-memory"></a>
**[Claude Code]** Claude Code documentation. *How Claude remembers your project.* <https://code.claude.com/docs/en/memory>\
*Used for:* it reads `CLAUDE.md`, which can import `AGENTS.md`; its advice is less than 200 lines per file; `CLAUDE.local.md` is for personal notes; `/context all` lists what was loaded.

<a id="claude-code-skills"></a>
**[Claude Code skills]** Claude Code documentation. *Skills.* <https://code.claude.com/docs/en/skills>. Read on 2026-12-27.\
*Used for:* personal skills are in `~/.claude/skills/`, one folder for each, and work in all projects on that computer.

<a id="claude-code-costs"></a>
**[Claude Code costs]** Claude Code documentation. *Manage costs effectively.* <https://code.claude.com/docs/en/costs>. Read on 2026-12-26.\
*Used for:* the names of a connector's tools and its instructions are in the conversation, even when no tool is used.

<a id="antigravity-rules"></a>
**[Antigravity rules]** Google Antigravity documentation. *Rules.* <https://antigravity.google/docs/rules/>\
*Used for:* it reads `AGENTS.md` from the project folder up to the top of the repo, and shows the rules under Customizations.

<a id="codex-agents"></a>
**[Codex]** Codex documentation. *Custom instructions with AGENTS.md.* <https://learn.chatgpt.com/docs/agent-configuration/agents-md>\
*Used for:* it reads one file per folder, up to 32 KiB in total unless you change that; `AGENTS.override.md` replaces `AGENTS.md`; personal rules go in `~/.codex`.

<a id="codex-skills"></a>
**[Codex skills]** Codex documentation. *Build skills.* <https://learn.chatgpt.com/docs/build-skills>. Read on 2026-12-27.\
*Used for:* personal skills are in `$HOME/.agents/skills`.

<a id="grok-build-rules"></a>
**[Grok Build]** Grok Build documentation. *Rules.* <https://docs.grok.com/build/agents-window/rules>\
*Used for:* it reads `AGENTS.md`.

<a id="cursor-renamed"></a>
**[Cursor renamed]** The New Stack. *SpaceX folds Cursor into Grok Build.* 2026-12-01. <https://thenewstack.io/spacex-cursor-grok-build/>\
*Used for:* Cursor's new name. [Cursor's own blog](https://cursor.com/blog) says the same.

<a id="opencode-instructions"></a>
**[OpenCode]** OpenCode documentation. *Instructions.* <https://opencode.ai/docs/instructions/>\
*Used for:* it reads `AGENTS.md`, which wins over `CLAUDE.md` in the same folder.

<a id="hermes-context"></a>
**[Hermes Agent]** Hermes Agent documentation. *Context files.* <https://hermesagent.com/docs/user-guide/features/context-files>\
*Used for:* it loads one kind of project file, the first it finds: `AGENTS.override.md` comes before `AGENTS.md`, and that before `CLAUDE.md`.

<a id="openclaw-prompt"></a>
**[OpenClaw]** OpenClaw documentation. *System prompt.* <https://docs.openclaw.ai/concepts/system-prompt>\
*Used for:* when a session works in another folder, that folder adds its own `AGENTS.md`; it takes up to 20,000 characters of each file unless you change that; `/context list` shows what the agent gets.

<a id="copilot-instructions"></a>
**[GitHub Copilot]** GitHub Docs. *Support for different types of custom instructions.* <https://docs.github.com/en/copilot/reference/custom-instructions-support>\
*Used for:* where Copilot reads `AGENTS.md`, and where it isn't listed.

<a id="gemini-cli"></a>
**[Gemini CLI]** Gemini CLI documentation. *Provide context with GEMINI.md files.* <https://geminicli.com/docs/cli/gemini-md/>\
*Used for:* it reads `GEMINI.md`. For free and Google One users, Antigravity CLI replaced it on 2026-06-18.

## How other projects treat AI-written changes

Checked on 2026-12-23.

<a id="linux-ai"></a>
**[Linux kernel]** The Linux kernel documentation. *AI Coding Assistants.* <https://docs.kernel.org/process/coding-assistants.html>\
*Used for:* agents must not add a `Signed-off-by` line; the person who submits reviews everything and takes full responsibility.

<a id="llvm-ai"></a>
**[LLVM]** LLVM. *AI Tool Use Policy.* <https://llvm.org/docs/AIToolPolicy.html>\
*Used for:* a person in the loop who reviews everything and takes responsibility; AI use has to be disclosed; no agents that act without human approval.

<a id="python-ai"></a>
**[Python]** Python Developer's Guide. *Guidelines for using AI tools.* <https://devguide.python.org/getting-started/ai-tools/>\
*Used for:* authors must be able to explain their change in their own words. Naming the tools is appreciated there, not required.

## Running the project on GitHub

Checked on 2026-12-23.

<a id="github-rulesets"></a>
**[GitHub rulesets]** GitHub Docs. *About rulesets.* <https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets>\
*Used for:* the rules on `main`. They work in public repositories on every plan, and anyone who can read the repo can see them.

<a id="github-approvals"></a>
**[GitHub approvals]** GitHub Docs. *Approving a pull request with required reviews.* <https://docs.github.com/en/pull-requests/how-tos/review-pull-requests/approving-a-pull-request-with-required-reviews>\
*Used for:* authors cannot approve their own pull requests.

<a id="github-merges"></a>
**[GitHub merges]** GitHub Docs. *Configuring commit squashing for pull requests.* <https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/configuring-commit-squashing-for-pull-requests>\
*Used for:* the merged commit takes its title from the only commit, or from the pull request if there are several.

<a id="github-noreply"></a>
**[GitHub noreply]** GitHub Docs. *Email addresses reference.* <https://docs.github.com/en/account-and-profile/reference/email-addresses-reference>\
*Used for:* the private `noreply` address anyone can use in commits.

<a id="github-actions-security"></a>
**[GitHub Actions security]** GitHub Docs. *Secure use reference.* <https://docs.github.com/en/actions/reference/security/secure-use>\
*Used for:* pinning actions to a full commit SHA, least access for tokens, and why `pull_request_target` is dangerous.

<a id="github-approving-runs"></a>
**[GitHub approving runs]** GitHub Docs. *Approving workflow runs from forks.* <https://docs.github.com/en/actions/how-tos/manage-workflow-runs/approve-runs-from-forks>\
*Used for:* the checks on a contributor's pull request may wait until a maintainer starts them (checked 2026-12-24).

<a id="github-actions-billing"></a>
**[GitHub Actions billing]** GitHub Docs. *GitHub Actions billing.* <https://docs.github.com/en/billing/concepts/product-billing/github-actions>\
*Used for:* GitHub's standard machines are free for public repositories, and don't use up the owner's monthly allowance (checked 2026-12-24).

<a id="dora"></a>
**[DORA]** DORA. *Trunk-based development.* <https://dora.dev/capabilities/trunk-based-development/>\
*Used for:* teams deliver better with three or fewer active branches and merges at least once a day, in data from 2016 and 2017.

## How each field already works

The published sources behind the [presets](../product/prd.md#presets). Each preset lists its own sources too (R10.03). The entries for v0.3.0 and v0.4.0 were checked on 2026-12-23.

<a id="vimeo"></a>
**[Vimeo]** Vimeo. *Guide to the video production process from concept to screen.* <https://vimeo.com/blog/post/video-production-process>\
*Used for* `video`: five stages: concept planning, pre-production, production, post-production, and promotion and distribution.

<a id="youtube-ai"></a>
**[YouTube on AI]** YouTube Help. *Disclosing use of GenAI content.* <https://support.google.com/youtube/answer/14328491>\
*Used for* `video`: realistic content that was made or meaningfully changed with AI has to be disclosed. Help with a script, a title or captions doesn't.

<a id="youtube-paid"></a>
**[YouTube on paid promotion]** YouTube Help. *Add branded content restrictions & disclosure labels.* <https://support.google.com/youtube/answer/154235>\
*Used for* `video`: paid promotion has to be declared in the video's details.

<a id="post-haste"></a>
**[Post Haste]** Digital Rebellion. *Post Haste.* <https://www.digitalrebellion.com/posthaste/>\
*Used for* `video`: a tool that sets up projects from file and folder templates, for photographers, video and audio professionals, and designers.

<a id="hubspot"></a>
**[HubSpot]** HubSpot Knowledge Base. *Set up and manage object pipelines.* <https://knowledge.hubspot.com/object-settings/set-up-and-customize-pipelines>\
*Used for* `client-outreach`: leads are tracked through stages. The defaults are New, Attempting, Connected, Qualified and Disqualified.

<a id="tier"></a>
**[TIER]** Project TIER. *TIER Protocol 4.0.* <https://www.projecttier.org/tier-protocol/protocol-4-0/>\
*Used for* `research`: a default hierarchy of folders and files for a research project.

<a id="prisma"></a>
**[PRISMA]** PRISMA statement. *PRISMA 2020 flow diagram.* <https://www.prisma-statement.org/prisma-2020-flow-diagram>\
*Used for* `research`: a systematic review runs in phases and records how many sources were included and excluded, and why.

<a id="icmje-ai"></a>
**[ICMJE on AI]** International Committee of Medical Journal Editors. *Use of Artificial Intelligence in Publishing.* <https://www.icmje.org/recommendations/browse/artificial-intelligence/>\
*Used for* `research`: AI isn't listed as an author, and its users say which tool they used and for what.

<a id="uw-podcasting"></a>
**[UW podcasting]** University of Washington Libraries. *The Production Process.* <https://sites.uw.edu/libstory/podcasting/the-production-process/>\
*Used for* `podcast`: podcasts are made in stages that can be repeated or skipped.

<a id="ap"></a>
**[AP]** The Associated Press. *Telling the Story.* <https://www.ap.org/about/news-values-and-principles/telling-the-story/>\
*Used for* `writing`: AP doesn't alter quotations, even to correct grammar.

<a id="addie"></a>
**[ADDIE]** University of Washington Bothell. *ADDIE Model.* <https://www.uwb.edu/it/addie>\
*Used for* `teaching`: five phases: analyze, design, develop, implement and evaluate.

<a id="iso-17100"></a>
**[ISO 17100]** Kent State University. *What Is ISO 17100?* <https://www.kent.edu/mcls/translation-ma/blog/what-is-iso-17100>\
*Used for* `translation`: the standard requires a first translation, a revision and a final verification. We read this summary, not the paid standard.

<a id="genealogical-proof"></a>
**[Genealogical Proof Standard]** Board for Certification of Genealogists. *Ethics and Standards.* <https://bcgcertification.org/ethics-standards>\
*Used for* `family-history`: complete and accurate source citations are one of the standard's five parts.

<a id="job-search-log"></a>
**[Job-search log]** Washington State Employment Security Department. *Job-search log.* <https://esd.wa.gov/media/1045>\
*Used for* `job-search`: people who claim unemployment benefits there must keep a weekly log of their job-search contacts.

<a id="darktable"></a>
**[darktable]** darktable 5.8 user manual. *An introduction to darktable's workflow.* <https://docs.darktable.org/usermanual/5.8/en/overview/workflow/>\
*Used for* `photography`: the steps run from import and review to processing and export. The manual's page on [collections](https://docs.darktable.org/usermanual/5.8/en/module-reference/utility-modules/shared/collections/) says it's best to leave imported files alone outside the app.

<a id="recording-academy"></a>
**[Recording Academy]** Recording Academy. *2025 Delivery Recommendations for Recorded Music Projects.* <https://barryrudolph.com/extras/pe_guidebook_241016.pdf>\
*Used for* `music`: a sample folder hierarchy for a project, rules for file names and a metadata checklist. We read this copy, which isn't on the Academy's own site.

<a id="double-diamond"></a>
**[Double Diamond]** Design Council. *The Double Diamond.* <https://www.designcouncil.org.uk/resources/the-double-diamond/>\
*Used for* `design`: four phases: discover, define, develop and deliver.

<a id="inkscape"></a>
**[Inkscape]** Inkscape Beginners' Guide. *Importing Pictures into a Document.* <https://inkscape-manuals.readthedocs.io/en/latest/import-pictures.html>\
*Used for* `design`: when a linked picture or the drawing itself is moved, the link between them breaks.

<a id="oasis"></a>
**[OASIS]** UK Government Communications. *OASIS: planning government communications.* <https://www.communications.gov.uk/publication/oasis-planning-government-communications/>\
*Used for* `marketing`: five steps: objectives, audience and insights, strategy and ideas, implementation, and scoring and evaluation.

<a id="govuk-events"></a>
**[GOV.UK events]** GOV.UK. *Organising a voluntary event: a 'can do' guide.* <https://www.gov.uk/government/publications/can-do-guide-for-organisers-of-voluntary-events/the-can-do-guide-to-organising-and-running-voluntary-and-community-events>\
*Used for* `events`: planning often follows the same pattern, in eight steps, from a clear purpose to clearing up afterwards.

<a id="grants-gov"></a>
**[Grants.gov]** Grants.gov. *Grants 101.* <https://www.grants.gov/learn-grants/grants-101>\
*Used for* `grants`: a grant goes through three phases: pre-award, award and post-award.

<a id="nih-ai"></a>
**[NIH on AI]** US National Institutes of Health, in the Federal Register. *Supporting Fairness and Originality in NIH Research Applications.* 2025-08-05. <https://www.govinfo.gov/content/pkg/FR-2025-08-05/html/2025-14744.htm>\
*Used for* `grants`: the NIH doesn't consider applications substantially developed by AI to be the applicant's original ideas.

<a id="aqua-book"></a>
**[AQuA Book]** UK Government Analysis Function and others. *The AQuA Book.* <https://www.gov.uk/guidance/the-aqua-book>\
*Used for* `data-analysis`: four stages: engagement and scoping; design; analysis; and delivery, communication and sign-off. It asks for a log of assumptions and one of decisions.

<a id="irs-records"></a>
**[IRS records]** US Internal Revenue Service. *What kind of records should I keep.* <https://www.irs.gov/businesses/small-businesses-self-employed/what-kind-of-records-should-i-keep>\
*Used for* `records`: supporting documents are organised by year, and by type of income or expense.

<a id="kcs"></a>
**[KCS]** Consortium for Service Innovation. *KCS v6 Practices Guide.* <https://library.serviceinnovation.org/KCS/KCS_v6/KCS_v6_Practices_Guide>\
*Used for* `support-answers`: support teams capture, structure, reuse and improve what they know, in a loop.

<a id="colorado-files"></a>
**[Colorado rule 6.20]** Legal Information Institute. *4 CCR 725-1, ch. 6: Practice Standards.* <https://www.law.cornell.edu/regulations/colorado/title-4/agency-725/division-1/chapter-6>\
*Used for* `real-estate`: brokers in Colorado keep a file for every transaction for four years, and a checklist names the documents it needs. Rules differ by state.

<a id="edrm"></a>
**[EDRM]** EDRM. *Current EDRM Model.* <https://edrm.net/edrm-model/current/>\
*Used for* `document-review`: review is one of several stages, alongside collection, processing, analysis and production.

<a id="aba-ai"></a>
**[ABA opinion on AI]** The Bar Examiner. *Generative Artificial Intelligence Tools: ABA Formal Opinion 512 Provides Needed Guidance on the Benefits and Burdens of Lawyers' Use of GAI.* 2024. <https://thebarexaminer.ncbex.org/article/fall-2024/generative-artificial-intelligence-tools/>\
*Used for* `document-review`: a client's informed consent is needed before information about their case goes into a self-learning AI tool, and document review needs more independent checking than using AI for ideas. We read this article, not the opinion itself.

<a id="fema-kit"></a>
**[FEMA kit]** Ready.gov. *Emergency Financial First Aid Kit: checklists and forms.* <https://www.ready.gov/sites/default/files/2020-03/ready_emergency-financial-first-aid-toolkit-checklists-and-forms.pdf>\
*Used for* `household`: papers fall into four groups, and each checklist has a date column that shows when to review a document.

## Law

<a id="can-spam"></a>
**[CAN-SPAM Act]** Legal Information Institute. *15 U.S. Code § 7704.* <https://www.law.cornell.edu/uscode/text/15/7704>\
*Used for* `client-outreach`: in the US, a commercial email has to say that it's an advertisement (unless the reader agreed beforehand), how to get no more of them, and a postal address of the sender.

<a id="govuk-marketing"></a>
**[GOV.UK marketing]** GOV.UK. *Marketing and advertising: the law. Direct marketing.* <https://www.gov.uk/marketing-advertising-law/direct-marketing>\
*Used for* `client-outreach`: in the UK, marketing emails to individual customers need their permission, and every one has to offer a way out.

<a id="eu-ai-act"></a>
**[EU AI Act]** *Annex III: High-Risk AI Systems Referred to in Article 6(2)*, unofficial copy. <https://artificialintelligenceact.eu/annex/3/>\
*Used for:* AI that filters job applications, evaluates candidates or evaluates learning outcomes is listed as high-risk.

<a id="fake-reviews"></a>
**[Fake reviews rule]** Legal Information Institute. *16 CFR § 465.2.* <https://www.law.cornell.edu/cfr/text/16/465.2>\
*Used for* `marketing`: a US federal rule bans writing, creating or selling fake reviews and testimonials.

<a id="fair-housing"></a>
**[Fair-housing adverts]** Legal Information Institute. *24 CFR § 100.75.* <https://www.law.cornell.edu/cfr/text/24/100.75>\
*Used for* `real-estate`: in the US, a housing advert can't show a preference based on race, colour, religion, sex, handicap, familial status or national origin.
