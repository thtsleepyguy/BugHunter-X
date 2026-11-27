# Working on BugHunter-X

This repository is a defensive local audit toolkit. Keep target files as data; never import or execute an audited project. Preserve explicit authorization scope, redacted evidence and truthful coverage reporting. No network or offensive automation in the core scanner.

Run `python -m unittest discover -s tests -v` after code changes. Shared skill sources live in `bughunter_x/skills`; adapter destinations are in `bughunter_x/install.py`. Keep documentation-verified formats separate from actual runtime-agent validation. Do not claim checks passed without running them.

For user-requested installation, follow INSTALL.md. The root install.ps1 and install.sh are standalone skill installers; installers/ contains the original Python-backed wrappers. When changing a shared skill, deliberately update the pinned payload revision and checksums in both root installers, and retest offline and live-download installation. Never silently point payload downloads at a moving branch.
