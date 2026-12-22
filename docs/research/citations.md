---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-23
---

# Citations

Every outside source a folderflow document relies on. Documents link to an entry here instead of repeating the reference. Paper details come from arXiv's own metadata; specifications and standards link to their official pages.

**Rule for contributors:** a claim about research, a standard or a platform needs an entry here. A claim we can't source is labelled as an assumption, or left out.

## Papers

<a id="1"></a>
**[1]** Jake Van Clief and David McDermott. *Interpretable Context Methodology: Folder Structure as Agentic Architecture.* arXiv:2603.16021, 2026. <https://arxiv.org/abs/2603.16021>\
*Used for:* the folder-as-workflow approach and its stated limits (sequential stages, a person decides at branches, local-first, not for real-time multi-agent work); observability without traceability; evidence from practitioner reports on a single model family.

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
*Used for:* flat, one-level disclosure performed best; a second routing level did not help and sometimes hurt accuracy.

<a id="8"></a>
**[8]** Xiangyi Li et al. *SkillsBench: Benchmarking How Well Agent Skills Work Across Diverse Tasks.* arXiv:2602.12670, 2026. <https://arxiv.org/abs/2602.12670>\
*Used for:* curated skills raised scores by 28.8 points in natural science, 24.1 in media and content production (only 5 of the 87 tasks) and 11.6 in software engineering; skills that models wrote for themselves scored below having none; short skills beat exhaustive ones.

## Specifications and standards

<a id="agent-skills"></a>
**[Agent Skills]** Agent Skills specification. <https://agentskills.io/specification>\
*Used for:* `SKILL.md` recommended under 500 lines; a skill's `name` matches its folder; script language depends on the agent, with Python, Bash and JavaScript named as common.

<a id="agent-skills-clients"></a>
**[Agent Skills clients]** Agent Skills, Client Showcase: products that support the format. <https://agentskills.io/clients>\
*Used for:* Claude, Claude Code, ChatGPT & Codex, Cursor, OpenCode, Hermes Agent and OpenClaw support Agent Skills (checked 2026-12-23).

<a id="antigravity-skills"></a>
**[Antigravity]** Google Antigravity documentation, Agent skills. <https://antigravity.google/docs/skills>\
*Used for:* Antigravity supports skills as folders with a `SKILL.md`, loaded from `.agents/skills/` in the workspace or a global folder (checked 2026-12-15).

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

<a id="github-aup"></a>
**[GitHub AUP]** GitHub Acceptable Use Policies. <https://docs.github.com/en/site-policy/acceptable-use-policies/github-acceptable-use-policies>\
*Used for:* promotion in a repository is allowed when it relates to the project; advertising in issues or in other people's repositories is not.

## How people use AI at work

<a id="economic-index"></a>
**[Economic Index]** Anthropic. *Anthropic Economic Index report: Undercurrents.* December 2026. <https://www.anthropic.com/research/economic-index-december-2026-report>\
*Used for:* after computing, the most common tasks in people's work conversations with Claude are office and administrative (12% on average), arts and media (10%) and education (8%).

## Agent apps and platforms

Checked 2026-12-23. These pages change often, so we re-read them before each release.

<a id="claude-skills"></a>
**[Claude skills]** Claude Help Center. *Use skills in Claude.* <https://support.claude.com/en/articles/12512180-use-skills-in-claude>\
*Used for:* skills are available on every Claude plan, including Free, once code execution is switched on.

<a id="claude-skill-zip"></a>
**[Claude skill ZIP]** Claude Help Center. *How to create custom skills.* <https://support.claude.com/en/articles/12512198-how-to-create-custom-skills>\
*Used for:* a skill is packaged as a ZIP with the skill folder at its root.

<a id="cowork"></a>
**[Claude Cowork]** Claude Help Center. *Get started with Claude Cowork.* <https://support.claude.com/en/articles/13345190-get-started-with-claude-cowork>\
*Used for:* available on paid plans; on desktop it can read and write local files; the page doesn't say it reads `AGENTS.md`.

<a id="chatgpt-skills"></a>
**[ChatGPT skills]** OpenAI Help Center. *Skills in ChatGPT.* <https://help.openai.com/en/articles/20001066-skills-in-chatgpt>\
*Used for:* skills are listed for Business, Enterprise, Healthcare and Edu users. Personal plans aren't listed.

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
*Used for:* published plugins for Claude's own apps already cover sales outreach.

## How each field already works

The published sources behind the [presets](../product/prd.md#presets). Each preset lists its own sources too (R10.03).

<a id="vimeo"></a>
**[Vimeo]** Vimeo. *Guide to the video production process from concept to screen.* <https://vimeo.com/blog/post/video-production-process>\
*Used for* `video`: five stages: concept planning, pre-production, production, post-production, and promotion and distribution.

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

## Law

<a id="eu-ai-act"></a>
**[EU AI Act]** *Annex III: High-Risk AI Systems Referred to in Article 6(2)*, unofficial copy. <https://artificialintelligenceact.eu/annex/3/>\
*Used for:* AI that filters job applications, evaluates candidates or evaluates learning outcomes is listed as high-risk.

## Still to come

More standards (Conventional Commits, Keep a Changelog, the Developer Certificate of Origin, Contributor Covenant, MADR, Diátaxis, PEP 8) are added here with the contribution and engineering docs that use them.
