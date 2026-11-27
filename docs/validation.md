# Actual validation results

## Easier installation update — 2026-11-28

- Windows / Python 3.12.10: 42 tests ran, 38 passed, 4 skipped, no failures. This includes integration tests of the root PowerShell installer and the POSIX installer through Git Bash. The four skips are symlink-creation tests denied by Windows (WinError 1314).
- Both root installers downloaded the real pinned skill payload from GitHub, verified its checksums and installed all 12 adapter files in separate temporary projects.
- Integration tests cover default-current-folder setup, one/all adapters, paths with spaces and brackets, repeat installation, preview mode, edited-file preservation, invalid agents, invalid parent paths and tampered content. Link rejection is tested on systems that allow fixture symlinks.
- The original published MVP passed [all nine Windows/Linux/macOS CI jobs](https://github.com/thtsleepyguy/BugHunter-X/actions/runs/46055110051). The updated workflow also runs live payload downloads; consult [Actions](https://github.com/thtsleepyguy/BugHunter-X/actions) for the new run's actual outcome.
- The plain-language installation route is documented for agents in INSTALL.md. File installation has been exercised; no independent end-to-end interactive-agent installation or skill-discovery evaluation has been performed.

## Initial MVP validation — 2026-11-27

Checked on Windows with Python 3.12.10 on 2026-11-27.

| Check | Observed result |
| --- | --- |
| `python -m unittest discover -s tests -v` | 24 tests: 22 passed, 2 skipped, no failures |
| Real symlink tests | 2 skipped because Windows denied symlink creation (WinError 1314); mocked directory-link pruning test passed |
| Windows PowerShell installer | Passed for all four adapters, including a target path containing spaces |
| Unix installer syntax | `bash -n installers/install.sh` passed using Git Bash |
| Unix installer execution | Passed using Git Bash on Windows, all four adapters |
| CLI synthetic review | JSON and Markdown passed; three candidates, dependency match and secret redaction verified |
| Wheel build | `pip wheel . --no-deps` passed in an isolated build environment |
| Installed wheel | Installed without network in a clean virtual environment; CLI and skill installation passed from outside the checkout; all four skills present in the wheel |
| Shared skill validation | All four SKILL.md files passed the bundled skill validator |

The default Windows policy blocked a direct PowerShell script invocation. The smoke test used a process-only execution-policy override; the installer itself does not alter policy. The first wheel attempt without build isolation failed because setuptools was absent; the isolated build succeeded.

Git Bash execution is not a native Linux/macOS test. Native OS and additional Python versions are configured in CI; their results must be read from actual workflow runs. Agent skill destinations and metadata are tested locally, but interactive agent discovery and behavior have not been tested.
