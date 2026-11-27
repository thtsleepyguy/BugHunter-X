# Optional Python scanner

The agent skills work without this CLI. Install it when you want repeatable offline candidate checks, dependency inventory and JSON/Markdown output.

## Install

Requires Python 3.10+. No Git clone is necessary:

```console
python -m pip install "https://github.com/thtsleepyguy/BugHunter-X/archive/refs/heads/main.zip"
python -m bughunter_x --help
```

Use your own virtual environment when appropriate. On many Unix systems, use `python3` instead of `python`. From an existing checkout, `python -m pip install .` also works. Runtime dependencies are empty; Python packaging tools may be downloaded while building. Your target project's dependencies are not needed.

## Scope and review

Copy [scope.example.json](../examples/scope.example.json) to a private file outside the audited root. Fill in the real absolute root, authorizing party, purpose, future timezone-aware expiry and exclusions. Set `authorized` to `true` only when you have permission.

```console
python -m bughunter_x scan --scope /private/scope.local.json --format markdown --output /private/security-review.md
python -m bughunter_x scan --scope /private/scope.local.json --advisories /private/advisories.json --fail-on high
```

Outputs must be new files outside the audited root. Without `--output`, the report goes to standard output. Exit codes: `0` completed below the chosen threshold; `1` candidates met `--fail-on`; `2` invalid scope/input or operational error. No matches does not mean secure.

Scope patterns match root-relative POSIX paths with Python fnmatch: `*` can span directories; exclusions win. Git, vendor, virtual environment and agent configuration directories are always excluded. Files larger than 1 MB, binary files, non-UTF-8 files, linked directories and unreadable content are reported as skipped or incomplete where applicable. Implicit vendor exclusions are not individually listed.

## What is checked

- Python AST: eval/exec, pickle deserialization and literal `shell=True`, with common import aliases.
- JavaScript / TypeScript: eval and innerHTML assignment patterns.
- Potential embedded credentials, with source excerpts omitted from reports.
- Simple exact requirements.txt pins and npm lockfile v2/v3 package inventory.
- Optional exact-version matches against a supplied offline advisory snapshot.

Without `--advisories`, advisory checking is explicitly marked **not run**. The [synthetic example](../examples/advisories.example.json) documents schema version 1: ID, ecosystem (`PyPI` or `npm`), normalized name, exact version and remediation. PyPI names use lowercase with runs of `-_.` converted to `-`. No version ranges, dependency resolution, markers, requirements includes, package.json-only inventory or live advisory lookup are provided. Record independently verified advisory sources and freshness in the final review.

## Limits

This is an experimental heuristic scanner. Findings are `needs-review`. It has no taint analysis, framework model, full secret detection, CVSS engine or proof of exploitability. Python alias handling can be confused by shadowing. JS patterns may match comments or miss equivalent expressions. It never imports, builds or executes audited project code.

Use a stable local snapshot with OS access controls. Scope records authorization; it cannot verify ownership. Path checks are not a security sandbox. [Security policy](../SECURITY.md).

## Checkout-based skill installers

The original Python-backed installers remain available for existing users and development:

```console
python -m bughunter_x install --project /absolute/project --agent codex --agent antigravity --agent claude --agent opencode --dry-run
```

Remove `--dry-run` to install. `installers/install.ps1` and `installers/install.sh` wrap this route. For easier setup without Python, use the root installers described in [getting started](getting-started.md).
