import argparse
import json
import sys
from pathlib import Path

from .core import audit, markdown
from .install import ADAPTERS, install


def main(argv=None):
    parser = argparse.ArgumentParser(description="BugHunter-X: authorized, local defensive checks")
    sub = parser.add_subparsers(dest="command", required=True)
    scan = sub.add_parser("scan", help="Read authorized local files; never execute target code")
    scan.add_argument("--scope", required=True, help="Explicit authorization JSON")
    scan.add_argument("--advisories", help="Offline exact-version advisory JSON snapshot")
    scan.add_argument("--format", choices=["json", "markdown"], default="json")
    scan.add_argument("--output", help="New report path; existing files are never overwritten")
    scan.add_argument("--fail-on", choices=["none", "medium", "high"], default="none")
    adapter = sub.add_parser("install", help="Install shared skills in a project")
    adapter.add_argument("--project", required=True)
    adapter.add_argument("--agent", choices=ADAPTERS, action="append", required=True)
    adapter.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.command == "install":
            print(json.dumps({"dry_run": args.dry_run, "files": install(args.project, args.agent, args.dry_run)}, indent=2))
            return 0
        report = audit(args.scope, args.advisories)
        output = json.dumps(report, indent=2) + "\n" if args.format == "json" else markdown(report)
        if args.output:
            target = Path(args.output)
            if target.resolve().is_relative_to(Path(report["scope"]["root"])):
                raise ValueError("Write reports outside the audited root to keep source scope read-only")
            with target.open("x", encoding="utf-8") as stream:
                stream.write(output)
        else:
            print(output)
        levels = {"medium": 1, "high": 2}
        return 1 if args.fail_on != "none" and any(levels[f["severity"]] >= levels[args.fail_on] for f in report["findings"]) else 0
    except (ValueError, OSError, TypeError, KeyError) as error:
        print(f"BugHunter-X error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
