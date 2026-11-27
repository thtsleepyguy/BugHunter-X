# Installation guide for coding agents

Use this guide when a user asks you to install BugHunter-X into their current project. That request authorizes installing its skill files; it does not authorize a security scan, changing application code or global agent settings.

## Choose the destination

Use the current user-selected project directory and your actual host agent:

| Your host | Adapter | Skill directory |
| --- | --- | --- |
| Codex | `codex` | `.agents/skills` |
| Antigravity | `antigravity` | `.agents/skills` |
| Claude Code | `claude` | `.claude/skills` |
| OpenCode | `opencode` | `.opencode/skills` |

If the host cannot be identified, install `all` and say which directories were created. Do not guess that an unlisted host supports these skills. No global install is required.

## Install

1. Read the root [PowerShell installer](install.ps1) or [POSIX installer](install.sh). They install plain Markdown skills without Python, Git, package scripts or application execution.
2. Run the installer for your host, pointing to the selected project. Download it from this repository when you do not have a checkout. For example, PowerShell supports `-Project <folder> -Agent codex`; POSIX supports `--project <folder> --agent codex`. See [exact examples](docs/getting-started.md#installation-options).
3. Preserve existing content. The installers preflight all destinations, refuse differing files and reject link/junction destinations. If a conflict is reported, explain the exact path; do not delete or overwrite it without the user's agreement. Repeat installs leave identical files alone.
4. Verify the four installed files: `bhx-source-review/SKILL.md`, `bhx-dependencies/SKILL.md`, `bhx-remediation/SKILL.md`, `bhx-report/SKILL.md`. Verify their checksums using the values in the installer and check their frontmatter names. Codex and Antigravity share a directory, so do not install a duplicate copy.
5. Report the target, adapter and paths. If your current runtime has a skill-discovery tool, check it. Otherwise explain that a session restart may be needed and that file verification does not prove runtime loading.

The bootstrap installers pin skill content to revision `6f89776473d065c75835225e725cddbbf994b5e6`; their embedded checksums match that revision. A `main` installer can evolve while its skill payload remains pinned. Review the installer before execution, just as you would for other project setup scripts.

If shell execution is unavailable but you can fetch and write files, copy the same four Markdown files from the pinned revision into the appropriate directory and verify the same hashes. If neither route is available, explain the missing access and point the user to the [manual guide](docs/getting-started.md). Never claim an installation you could not verify.

## Optional scanner

The agent skills do not require the Python CLI. Install it only if the user wants deterministic local checks; follow [the CLI guide](docs/cli.md). Do not install target-project dependencies to run BugHunter-X. Before starting any review, agree on the authorized local root, exclusions, purpose and expiry; the CLI requires an explicit scope file.
