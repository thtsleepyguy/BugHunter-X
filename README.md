![BugHunter-X. Security review inside your coding agent. Artwork in Wajdan Ali's black, warm white and red portfolio palette.](docs/assets/bughunter-x-hero.png)

# BugHunter-X

Defensive security review for **Codex, Antigravity, Claude Code and OpenCode**.

[![Tests](https://github.com/thtsleepyguy/BugHunter-X/actions/workflows/tests.yml/badge.svg)](https://github.com/thtsleepyguy/BugHunter-X/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-E32222)](LICENSE)

Four shared skills for source review, dependency assessment, remediation and reporting. Use your existing coding agent. No extra paid API is required by the toolkit.

## Just ask your AI to install it

Open your project in your coding agent and paste:

```text
Install BugHunter-X from https://github.com/thtsleepyguy/BugHunter-X into my current project. Follow INSTALL.md, choose the adapter for the agent I'm using, preserve existing files, and verify the four skills were installed. Do not start a security review yet.
```

Your agent reads the [installation guide for agents](INSTALL.md), installs the right skill files and checks the result. It needs GitHub/web access and permission to write to your project. If either is unavailable, use the command below or the [manual guide](docs/getting-started.md). This is a plain-language request, not a special slash command.

## Prefer one command?

Run it **inside the project you want to review**. The default installs the shared Codex + Antigravity skills. No Git, Python or administrator access is needed for this skill installation.

### Windows PowerShell

```powershell
irm https://raw.githubusercontent.com/thtsleepyguy/BugHunter-X/main/install.ps1 | iex
```

### macOS / Linux

```sh
curl -fsSL https://raw.githubusercontent.com/thtsleepyguy/BugHunter-X/main/install.sh | sh
```

The Unix command needs the usual `curl` and `sha256sum` or `shasum` utilities. The scripts download four files from a pinned revision, verify SHA-256 checksums and preserve existing content. They install skills only; the [Python scanner](docs/cli.md) is optional. You can [read the PowerShell script](install.ps1) or [shell script](install.sh) first.

For Claude Code, OpenCode, all adapters, preview mode or a different folder, see [installation options](docs/getting-started.md#installation-options).

## From installation to your first review

1. **Open your project.** Start your coding agent in the repository you own or are authorized to review.
2. **Install.** Paste the AI request above, or run the command for your operating system.
3. **Check.** Restart the agent session if needed. Ask it to list the four `bhx-*` skills and their installed paths. Installed files and runtime discovery are separate checks.
4. **Set the scope.** Ask: “Use bhx-source-review. Help me define the authorized files and exclusions before starting a local static review.” Agree separately before running project code or making fixes.

Need more detail? Follow the [step-by-step guide](docs/getting-started.md).

## The four skills

| Skill | What it does |
| --- | --- |
| `bhx-source-review` | Traces trust boundaries and checks security-sensitive code paths. |
| `bhx-dependencies` | Inventories dependencies and separates advisory evidence from exploitability. |
| `bhx-remediation` | Guides agreed fixes and focused regression tests. |
| `bhx-report` | Produces redacted, evidence-based reports with explicit coverage gaps. |

The optional offline CLI adds Python and JavaScript/TypeScript heuristic checks, credential candidates, dependency inventory and exact-version advisory matching. Findings start as **needs-review**, not confirmed vulnerabilities. [CLI reference and limitations →](docs/cli.md)

## Agent locations

| Agent | Project skill directory |
| --- | --- |
| Codex / Antigravity | `.agents/skills/` — one shared copy |
| Claude Code | `.claude/skills/` |
| OpenCode | `.opencode/skills/` |

Formats are [checked against official documentation](docs/compatibility.md). Interactive agent behavior still needs verification in the user's own session. Skills are instructions, not a sandbox.

## Project artwork

[![Install with a prompt. Black, warm white and red poster listing Codex, Antigravity, Claude Code and OpenCode.](docs/assets/bughunter-x-prompt-poster.png)](docs/assets/bughunter-x-prompt-poster.png)

The posters follow [Wajdan Ali's portfolio](https://wajdanali.vercel.app/). [Artwork files and design notes →](docs/assets/README.md)

## Validation, license and attribution

[Actual test results](docs/validation.md) · [GitHub Actions](https://github.com/thtsleepyguy/BugHunter-X/actions) · [Security policy](SECURITY.md) · [Contributing](CONTRIBUTING.md)

[MIT license](LICENSE). Independently implemented with inspiration from [Claude-BugHunter](https://github.com/elementalsouls/Claude-BugHunter). [Upstream attribution](NOTICE.md). No upstream source, skill text or offensive automation was copied.
