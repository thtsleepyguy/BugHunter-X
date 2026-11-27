# Start here

You can install BugHunter-X by asking your AI, or by pasting a single command. The default installs the Codex + Antigravity skills in the project you are currently using. Claude Code and OpenCode have their own options below.

## Option 1: ask your AI

1. Open your existing project in Codex, Antigravity, Claude Code or OpenCode.
2. Send this message:

   ```text
   Install BugHunter-X from https://github.com/thtsleepyguy/BugHunter-X into my current project. Follow INSTALL.md, choose the adapter for the agent I'm using, preserve existing files, and verify the four skills were installed. Do not start a security review yet.
   ```

3. Your agent reads the repository's installation instructions and installs the adapter. Allow project file access if your environment requires it.
4. Ask it to show the installed skill paths. Restart the session if the runtime has not discovered them yet.

The agent needs a way to read GitHub and write local files. The request does not add those capabilities to an agent that lacks them. Giving it the repository URL avoids relying on an ambiguous GitHub search.

## Option 2: Windows PowerShell

1. In File Explorer, open the project folder you want to use.
2. Right-click inside it and choose **Open in Terminal**. Select a PowerShell tab. You can also open PowerShell and run `Set-Location -LiteralPath 'D:\Projects\MyApp'`, using your own folder path.
3. Paste this line and press Enter:

   ```powershell
   irm https://raw.githubusercontent.com/thtsleepyguy/BugHunter-X/main/install.ps1 | iex
   ```

4. Look for **BugHunter-X is ready**. Restart your coding agent in the same project.

No Git, Python or administrator access is needed for this skill setup. The command downloads and runs this repository's [installer](../install.ps1); it does not change your machine's script execution policy or install global software.

## Option 3: macOS / Linux

1. Open Terminal in your project, or use `cd /path/to/my-app`.
2. Run:

   ```sh
   curl -fsSL https://raw.githubusercontent.com/thtsleepyguy/BugHunter-X/main/install.sh | sh
   ```

3. Look for **BugHunter-X is ready**, then restart your agent in this project.

This uses `sh`, `curl` and `sha256sum` or `shasum`, available on many standard Linux/macOS installations. No Python, Git or administrator access is required. [Read the installer](../install.sh) before running it if desired.

## Installation options

### Choose one agent or all agents

PowerShell — change `claude` to `opencode`, `codex`, `antigravity` or `all`:

```powershell
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/thtsleepyguy/BugHunter-X/main/install.ps1))) -Agent claude
```

macOS / Linux:

```sh
curl -fsSL https://raw.githubusercontent.com/thtsleepyguy/BugHunter-X/main/install.sh | sh -s -- --agent claude
```

Use `all` to install the four skills in all three supported directories. Codex and Antigravity share one directory, so all adapters create 12 Markdown files, not 16.

### Choose a folder and preview first

```powershell
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/thtsleepyguy/BugHunter-X/main/install.ps1))) -Project 'D:\Projects\MyApp' -Agent all -DryRun
```

```sh
curl -fsSL https://raw.githubusercontent.com/thtsleepyguy/BugHunter-X/main/install.sh | sh -s -- --project '/path/to/my-app' --agent all --dry-run
```

A preview downloads and verifies the skill content but writes no project files. Remove `-DryRun` or `--dry-run` when ready.

### Install without piping a download into the shell

Download [install.ps1](../install.ps1) or [install.sh](../install.sh), read it, then run it from the project folder. In PowerShell: `& 'C:\Downloads\install.ps1' -Agent all`. In a Unix shell: `sh /path/to/install.sh --agent all`. If a managed Windows policy blocks scripts, use your organization's approved process rather than changing machine policy.

### Offline installation

Download the source ZIP from GitHub on a connected machine and extract it. Then use its included skill sources:

```powershell
& 'C:\Downloads\BugHunter-X-main\install.ps1' -Project 'D:\Projects\MyApp' -Agent all -SourcePath 'C:\Downloads\BugHunter-X-main'
```

```sh
sh /path/to/BugHunter-X-main/install.sh --project /path/to/my-app --agent all --source /path/to/BugHunter-X-main
```

The same checksum checks still apply. No network is used when a local source path is supplied. If skills in a future checkout differ from the installer's pinned payload, use the Python installer from that checkout or the matching pinned sources.

## Verify your installation

For Codex / Antigravity, you should have:

```text
your-project/
  .agents/skills/
    bhx-source-review/SKILL.md
    bhx-dependencies/SKILL.md
    bhx-remediation/SKILL.md
    bhx-report/SKILL.md
```

For Claude Code, look under `.claude/skills/`. For OpenCode, look under `.opencode/skills/`.

Ask your agent: **“List the installed BugHunter-X skills and their paths. Tell me if your current session can discover them.”** If it can only verify files, restart the session before trying to invoke a skill. Do not treat a copied file as proof that a particular agent loaded it.

## Start your first review

Send:

```text
Use bhx-source-review. Help me define the authorized local root, excluded files, purpose and expiry before reviewing. Start with static code review. Agree with me separately before executing project code or making changes.
```

The other skills are `bhx-dependencies`, `bhx-remediation` and `bhx-report`. You can request them by name in normal language. Some agents also expose skills as slash commands; see your own agent's current skill menu.

For scanner-generated JSON or Markdown, follow [the optional CLI guide](cli.md). Skill installation alone does not install that executable.

## Troubleshooting and removal

| What happened | What to do |
| --- | --- |
| Existing file differs | Review the named file. Move your own edited copy aside only if you choose, then retry. Nothing is automatically overwritten. |
| Integrity check failed | No project files are written. Retry from the official repository, or use the matching offline sources. |
| Download blocked | Check GitHub access, or use the offline installation above. |
| Wrong folder | Remove only the installed `bhx-*` directories there, then rerun in the intended project. |
| Agent cannot see the skills | Check the adapter directory, restart the session and inspect the agent's skill list. |
| Python command missing | Python is only needed for the optional scanner and the older checkout-based installers. |

To uninstall, remove only the four named `bhx-*` folders from the adapter's skill directory. Leave other skills and parent configuration folders alone. Codex and Antigravity use the same files. Reinstalling identical files is safe; automatic replacement of edited skills is intentionally not supported.
