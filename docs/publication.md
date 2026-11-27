# Publication preparation

Target: `thtsleepyguy/BugHunter-X`, MIT license, initial version 0.1.0.

On 2026-11-27, the connected GitHub repository API returned 404 for the proposed name and repository search returned no visible match. A separate GitHub API sign-in check confirmed the account `thtsleepyguy`. A missing visible repository is evidence the name appears unused, not a reservation or trademark check; only creation confirms availability.

Status: prepared locally; no GitHub repository has been created and no code has been pushed. The request to prepare publication is complete without publishing. No upstream implementation is included; see [NOTICE.md](../NOTICE.md).

From the preferred local checkout, publication can be completed with GitHub CLI after signing in as `thtsleepyguy`:

```console
gh auth status
gh repo create thtsleepyguy/BugHunter-X --public
git push -u origin main
```

The local origin is already set to `https://github.com/thtsleepyguy/BugHunter-X.git`. Recheck repository availability before creation. These are the next steps, not a claim that publication or hosted CI has run. The local machine did not have `gh` on PATH during preparation.
