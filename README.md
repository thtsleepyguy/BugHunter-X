# BugHunter-X

One defensive audit toolkit. Shared skills for multiple coding agents.

BugHunter-X 0.1.0 combines a dependency-free Python CLI with four reusable skills: source review, dependency assessment, remediation and reporting. It is an experimental MVP for authorized local repositories.

## What works

- Explicit, expiring local scope before any scan.
- Python AST checks for dynamic code execution, pickle deserialization and literal `shell=True`, including common import aliases.
- JavaScript/TypeScript heuristic candidates for eval and innerHTML assignment; embedded credential candidates with source values omitted.
- Simple pinned requirements.txt and npm lockfile v2/v3 inventory; optional exact-version matching against a supplied offline advisory snapshot.
- JSON and Markdown reports, stable candidate IDs, CWE, remediation guidance and coverage gaps.
- Project-scoped Codex and Antigravity adapters first, plus Claude Code and OpenCode skills.
- Windows PowerShell and Unix shell installers with collision protection and dry-run support in the Python installer.

No paid API is required by the toolkit. Your coding agent's normal access and usage limits still apply. The CLI itself does not call an LLM, access the network or execute audited code.

## Run from a checkout

Requires Python 3.10+. Replace `python` with your Python executable (`python3` on many Unix systems).

```console
python -m bughunter_x --help
python -m unittest discover -s tests -v
```

Optional installation into your own virtual environment: `python -m pip install .`. This adds the `bughunter-x` command. Do not install dependencies from the audited project to run this toolkit.

## Install skills in an existing project

Run from this toolkit's checkout. These commands copy only namespaced skill files; they do not install Python packages or alter global agent settings.

```powershell
./installers/install.ps1 -Project 'D:\Projects\MyApp' -Agent codex,antigravity
# Add -Python 'D:\Path\To\python.exe' when needed; preview with -DryRun.
```

If Windows blocks local scripts, use the Python installer command below, or run the reviewed script in a process with `powershell -NoProfile -ExecutionPolicy Bypass -File ./installers/install.ps1 -Project 'D:\Projects\MyApp'`. This does not change the machine's execution policy.

```sh
sh installers/install.sh /path/to/my-app codex antigravity
# Set PYTHON=/path/to/python3 if required.
```

All supported adapters, with an optional preview:

```console
python -m bughunter_x install --project /absolute/project --agent codex --agent antigravity --agent claude --agent opencode --dry-run
```

Remove `--dry-run` to install. Existing identical files are left alone; conflicting content fails before writing. Updates require reviewing and moving aside the old owned skill files. To uninstall, remove only the four `bhx-*` folders installed in the adapter's skill directory; Codex and Antigravity share them. See [verified formats and runtime limitations](docs/compatibility.md).

## Authorize and scan

Copy [the scope example](examples/scope.example.json) to a private local file **outside the audited root**. Fill in the actual absolute root, authorizing party, purpose, future timezone-aware expiry and exclusions. Set `authorized` to `true` only when you have permission. Patterns match root-relative POSIX paths using Python fnmatch: `*` can span directories; exclusions win. Vendor, environment, Git and agent configuration directories are always pruned. Files over 1 MB, binary and non-UTF-8 files are skipped and reported; skipped vendor directories are implicit exclusions. The scope attests authorization, it cannot verify ownership.

```console
python -m bughunter_x scan --scope /private/scope.local.json --format markdown --output /private/security-review.md
python -m bughunter_x scan --scope /private/scope.local.json --advisories /private/advisories.json --fail-on high
```

Report destinations must be outside the audited root and must not already exist. Standard output is used if `--output` is omitted. Exit codes: `0` completed below the chosen threshold, `1` candidates met `--fail-on`, `2` invalid scope/input or operational error. Zero matches does not mean secure; always inspect coverage gaps.

## Dependency checks

Without `--advisories`, only inventory is performed and the report says advisory checking was not run. The [synthetic snapshot example](examples/advisories.example.json) documents schema version 1: advisory ID, ecosystem (`PyPI` or `npm`), normalized package name, exact version and remediation. PyPI names use lowercase with runs of `-_.` converted to `-`. No version ranges, resolution, markers, requirements includes, package.json-only projects or live advisory lookup are supported. Supply independently verified evidence and record its source and freshness in the final review. Snapshot matching is not an exploitability verdict.

## Review and remediation

Ask your agent to use `bhx-source-review`, `bhx-dependencies`, `bhx-remediation` or `bhx-report`. The skills require evidence, trust-boundary analysis and honest validation status. They do not grant authority to execute tests or edit source: agree that scope separately. Remediation is agent-guided; there is no automatic patching engine.

Heuristic findings are `needs-review`. The scanner has no taint analysis, framework model, full secret detection, CVSS engine or proof of exploitability. Python alias handling is intentionally limited and can be confused by shadowing; JS checks can match comments or miss equivalent code. Use a stable local snapshot and OS isolation; path checks are not a sandbox. See [SECURITY.md](SECURITY.md).

## Validation and publication

See [actual validation results](docs/validation.md) and [publication status](docs/publication.md). CI defines Windows, Ubuntu and macOS tests on Python 3.10, 3.12 and 3.13; a workflow file alone is not evidence those jobs ran. Interactive agent behavior remains unverified.

## License and inspiration

[MIT](LICENSE). Independently implemented with inspiration from [Claude-BugHunter](https://github.com/elementalsouls/Claude-BugHunter); see [attribution](NOTICE.md). This project does not copy its offensive automation.
