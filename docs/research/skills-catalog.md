# Selecting External Skills

Primary sources consulted on December 27, 2026. Recommendations are by Brilliant.

Per [Agent Skills](https://agentskills.io/specification), a named directory contains `SKILL.md` with YAML frontmatter, name, description, and body, and may attach scripts, references, and assets. Load description first, then relevant instructions, and finally resources on demand. Compatibility, license, and metadata fields aid evaluation. Effective permissions depend on the client.

| Candidate to review | Selection and dependency | Reason to scope installation |
|---|---|---|
| [Anthropic frontend-design](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md) | UI design with local repository | Check per-folder license and avoid private documents. |
| [Addy Osmani](https://github.com/addyosmani/agent-skills) | Engineering practices, root MIT | Pick one task per workflow and avoid duplicate rules. |
| [Hugging Face](https://github.com/huggingface/skills) | Dataset management, root Apache-2.0 | Separate account, quota, and dataset rights. |
| [Remotion](https://github.com/remotion-dev/skills) | React composition rules | Requires compatible engine and Node versions; review engine license separately. |
| [n8n Expression Syntax](https://github.com/czlonkowski/n8n-skills/blob/main/skills/n8n-expression-syntax/SKILL.md) | Syntax reference in isolated environment, root MIT | Never supply production keys. |
| [Obsidian](https://github.com/obsidianmd/obsidian-skills) | Markdown and vault links, root MIT | Test on public notes. |
| [OpenHands](https://github.com/OpenHands/OpenHands) | Extensions and delegated execution | Evaluate runtime and isolation separately. |
| [Superpowers](https://github.com/obra/superpowers/blob/main/skills/systematic-debugging/SKILL.md) | Systematic debugging, root MIT | Require minimal reproduction before editing. |
| [Ponytail](https://github.com/GrabbyGrabby/ponytail/blob/main/docs/agent-portability.md) | Simplification and portability review | Do not transfer host-specific settings automatically. |
| [Graphify](https://github.com/Graphify-Labs/graphify/blob/v8/graphify/skill-pi.md) | Querying pre-indexed graphs | Check index freshness and code distribution. |

These are third-party candidates. The default install uses Brilliant's built-in instructions. [skills.sh](https://skills.sh/docs) can be used for discovery. Before installing, identify owner and commit, inspect diffs, each asset's license, requirements, and external calls. Exclude components without clear rights. Record the checksum, reproduce in an isolated environment, and re-evaluate on every update. A high ranking or clean scan does not guarantee integrity. See [local skill management](../skills/README.md).
