---
status: draft
owner: "@raju-h"
last-reviewed: 2026-12-15
---

# Citations

Every outside source a folderflow document relies on. Documents link to an entry here instead of repeating the reference. Paper details come from arXiv's own metadata; specifications and standards link to their official pages.

**Rule for contributors:** a claim about research, a standard or a platform needs an entry here. A claim we can't source is labelled as an assumption, or left out.

## Papers

<a id="1"></a>
**[1]** Jake Van Clief and David McDermott. *Interpretable Context Methodology: Folder Structure as Agentic Architecture.* arXiv:2603.16021, 2026. <https://arxiv.org/abs/2603.16021>
: Used for: the folder-as-workflow approach and its stated limits (sequential stages, a person decides at branches, local-first, not for real-time multi-agent work); observability without traceability; evidence from practitioner reports on a single model family.

<a id="2"></a>
**[2]** Daniel Jaroslawicz, Brendan Whiting, Parth Shah and Karime Maamari. *How Many Instructions Can LLMs Follow at Once?* arXiv:2507.11538, 2025. <https://arxiv.org/abs/2507.11538>
: Used for: instruction-following falls as instruction count grows; the best of 20 models followed about 68% of 500 instructions.

<a id="3"></a>
**[3]** Worawalan Chatlatanagulchai et al. *Agent READMEs: An Empirical Study of Context Files for Agentic Coding.* arXiv:2511.12884, 2025. <https://arxiv.org/abs/2511.12884>
: Used for: how agent context files are written and maintained in practice, from 2,303 files in 1,925 repositories.

<a id="4"></a>
**[4]** Qizheng Zhang et al. *Agentic Context Engineering: Evolving Contexts for Self-Improving Language Models.* arXiv:2510.04618, 2025. <https://arxiv.org/abs/2510.04618>
: Used for: contexts that evolve from execution feedback beat strong baselines (+10.6% on agent benchmarks, +8.6% on finance).

<a id="5"></a>
**[5]** Thibaud Gloaguen et al. *Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents?* arXiv:2602.11988, 2026. <https://arxiv.org/abs/2602.11988>
: Used for: context files raised inference cost by over 20%; model-generated files brought no significant change in success; developer-written files did better than model-generated ones.

<a id="6"></a>
**[6]** Jai Lal Lulla et al. *On the Impact of AGENTS.md Files on the Efficiency of AI Coding Agents.* arXiv:2601.20404, 2026. <https://arxiv.org/abs/2601.20404>
: Used for: `AGENTS.md` files linked to 28.64% lower median runtime and 16.58% fewer median output tokens (10 repositories, 124 pull requests).

<a id="7"></a>
**[7]** Yifeng He, Yinzhe Zhao, Jicheng Wang and Hao Chen. *Is Progressive Disclosure All You Need for Long-Context Agents?* arXiv:2607.17598, 2026. <https://arxiv.org/abs/2607.17598>
: Used for: flat, one-level disclosure performed best; a second routing level did not help and sometimes hurt accuracy.

## Specifications and standards

<a id="agent-skills"></a>
**[Agent Skills]** Agent Skills specification. <https://agentskills.io/specification>
: Used for: `SKILL.md` recommended under 500 lines; a skill's `name` matches its folder; script language depends on the agent, with Python, Bash and JavaScript named as common.

<a id="agent-skills-clients"></a>
**[Agent Skills clients]** Agent Skills home page, list of agents that support skills. <https://agentskills.io/>
: Used for: Claude Code, Cursor, OpenCode, Hermes Agent and OpenClaw support Agent Skills (checked 2026-12-15).

<a id="antigravity-skills"></a>
**[Antigravity]** Google Antigravity documentation, Agent skills. <https://antigravity.google/docs/skills>
: Used for: Antigravity supports skills as folders with a `SKILL.md`, loaded from `.agents/skills/` in the workspace or a global folder (checked 2026-12-15).

<a id="agents-md"></a>
**[AGENTS.md]** AGENTS.md, an open format for guiding coding agents. <https://agents.md/>
: Used for: `AGENTS.md` as the vendor-neutral entry file name.

<a id="semver"></a>
**[SemVer]** Semantic Versioning 2.0.0. <https://semver.org/spec/v2.0.0.html>
: Used for: version numbers; while the version is 0.y.z, anything may change.

<a id="python-versions"></a>
**[Python versions]** Status of Python versions, Python Developer's Guide. <https://devguide.python.org/versions/>
: Used for: Python 3.10 reached end of life on 2026-10-01, so 3.11 is the oldest version still receiving security fixes.

<a id="citation-file-format"></a>
**[CFF]** Citation File Format 1.2.0. <https://citation-file-format.github.io/>
: Used for: the `CITATION.cff` file behind GitHub's "Cite this repository".

<a id="github-aup"></a>
**[GitHub AUP]** GitHub Acceptable Use Policies. <https://docs.github.com/en/site-policy/acceptable-use-policies/github-acceptable-use-policies>
: Used for: promotion in a repository is allowed when it relates to the project; advertising in issues or in other people's repositories is not.

More standards (Conventional Commits, Keep a Changelog, the Developer Certificate of Origin, Contributor Covenant, MADR, Diátaxis, PEP 8) are added here with the contribution and engineering docs that use them.
