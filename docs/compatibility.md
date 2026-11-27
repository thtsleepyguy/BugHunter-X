# Agent format verification

Official documentation checked 2026-11-27. These are project-scoped skill adapters; they do not claim custom agent, command, hook or workflow support.

| Agent | Installed location | Official reference |
| --- | --- | --- |
| Codex | `.agents/skills/<name>/SKILL.md` | [Build skills](https://learn.chatgpt.com/docs/build-skills), local discovery section |
| Antigravity | `.agents/skills/<name>/SKILL.md` | [Agent skills](https://antigravity.google/docs/skills), App/CLI/IDE locations |
| Claude Code | `.claude/skills/<name>/SKILL.md` | [Skills](https://code.claude.com/docs/en/skills), project scope |
| OpenCode | `.opencode/skills/<name>/SKILL.md` | [Skills](https://opencode.ai/docs/skills/), discovery section |

All four use a directory with SKILL.md and YAML frontmatter. Shared files contain only name, description and Markdown instructions. Codex and Antigravity share one installed copy. Current Antigravity documentation also accepts legacy `.agent/skills`; this installer uses the current default. No global agent configuration is modified.

Automated adapter tests verify destinations, metadata, preservation of existing files and repeat installation. They cannot prove an agent selects or follows the skills. Actual interactive agent loading and behavior have not been tested in this MVP. Restart the chosen agent in the target project and request the named skill to conduct a runtime smoke test.
