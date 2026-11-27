import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from bughunter_x.core import audit, load_scope, markdown
from bughunter_x.install import install


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.root = self.base / "target"
        self.root.mkdir()
        self.scope = self.base / "scope.json"
        self.scope_data = {"schema_version": 1, "authorized": True, "authorized_by": "test-owner",
                           "purpose": "unit test", "root": str(self.root), "expires": "2099-01-01T00:00:00Z",
                           "include": ["*"], "exclude": []}
        self.save_scope()

    def save_scope(self):
        self.scope.write_text(json.dumps(self.scope_data), encoding="utf-8")

    def write(self, path, text):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-m", "bughunter_x", *args], capture_output=True, text=True)

    def test_authorization_required(self):
        for value in (False, "true", 1):
            self.scope_data["authorized"] = value
            self.save_scope()
            with self.assertRaises(ValueError):
                audit(self.scope)

    def test_expired_or_naive_scope_rejected(self):
        for expiry in ("2000-01-01T00:00:00Z", "2099-01-01T00:00:00", "bad"):
            self.scope_data["expires"] = expiry
            self.save_scope()
            with self.assertRaises(ValueError):
                load_scope(self.scope)

    def test_relative_root_rejected(self):
        self.scope_data["root"] = "."
        self.save_scope()
        with self.assertRaises(ValueError):
            audit(self.scope)

    def test_empty_include_rejected(self):
        self.scope_data["include"] = []
        self.save_scope()
        with self.assertRaises(ValueError):
            audit(self.scope)

    def test_python_aliases_and_safe_subprocess(self):
        self.write("app.py", "import subprocess as sp\nfrom pickle import loads as decode\nsp.run('x', shell=True)\ndecode(b'x')\nsp.run(['x'], shell=False)\n")
        self.assertEqual({f["rule"] for f in audit(self.scope)["findings"]}, {"PY-SHELL", "PY-PICKLE"})

    def test_no_execution(self):
        marker = self.base / "EXECUTED"
        self.write("app.py", f"from pathlib import Path\nPath({str(marker)!r}).touch()\neval('1')\n")
        self.assertEqual(len(audit(self.scope)["findings"]), 1)
        self.assertFalse(marker.exists())

    def test_secret_never_in_evidence(self):
        secret = "fake-credential-123456789"
        self.write("settings.py", f"api_key = '{secret}'\n")
        report = audit(self.scope)
        self.assertEqual(report["findings"][0]["rule"], "SECRET-CANDIDATE")
        self.assertNotIn(secret, json.dumps(report))
        self.assertNotIn(secret, markdown(report))

    def test_exclusion_and_vendor_pruning(self):
        self.write("private/a.py", "eval('1')")
        self.write("node_modules/a.py", "eval('1')")
        self.write("src/a.py", "eval('1')")
        self.scope_data["exclude"] = ["private/*"]
        self.save_scope()
        self.assertEqual([f["path"] for f in audit(self.scope)["findings"]], ["src/a.py"])

    def test_binary_large_and_bad_syntax_reported(self):
        (self.root / "binary").write_bytes(b"\x00bad")
        self.write("large", "x" * 1_000_001)
        self.write("bad.py", "def invalid(")
        self.assertEqual(len(audit(self.scope)["skipped_or_incomplete"]), 3)

    def test_symlink_does_not_escape(self):
        outside = self.base / "outside.py"
        outside.write_text("eval('1')")
        try:
            (self.root / "link.py").symlink_to(outside)
        except OSError as error:
            self.skipTest(f"OS does not allow symlinks: {error}")
        report = audit(self.scope)
        self.assertEqual(report["files_checked"], 0)
        self.assertEqual(len(report["skipped_or_incomplete"]), 1)

    def test_dependency_inventory_and_snapshot(self):
        self.write("requirements.txt", "Example_Pkg==1.0\nother>=2\n")
        self.write("package-lock.json", json.dumps({"lockfileVersion": 3, "packages": {"": {}, "node_modules/@sample/pkg": {"version": "2.0"}, "node_modules/x/node_modules/y": {"version": "3.0"}}}))
        snapshot = self.base / "advisories.json"
        snapshot.write_text(json.dumps({"schema_version": 1, "advisories": [{"id": "TEST-001", "ecosystem": "PyPI", "name": "example-pkg", "version": "1.0", "remediation": "Upgrade to a reviewed fixed release."}]}))
        report = audit(self.scope, snapshot)
        self.assertEqual(len(report["dependencies"]), 3)
        self.assertEqual(report["findings"][0]["advisory_id"], "TEST-001")
        self.assertEqual(len(report["skipped_or_incomplete"]), 1)

    def test_no_advisory_does_not_claim_clean(self):
        self.write("requirements.txt", "example==1.0\n")
        self.assertIn("not-run", audit(self.scope)["advisory_status"])

    def test_bad_manifest_is_coverage_gap(self):
        self.write("package-lock.json", "{")
        self.assertEqual(audit(self.scope)["skipped_or_incomplete"][0]["reason"], "invalid dependency manifest")

    def test_invalid_snapshot_fails(self):
        snapshot = self.base / "advisories.json"
        snapshot.write_text('{"schema_version":1,"advisories":[{}]}')
        with self.assertRaises(ValueError):
            audit(self.scope, snapshot)

    def test_cli_exit_codes(self):
        self.write("a.py", "eval('1')")
        self.assertEqual(self.run_cli("scan", "--scope", str(self.scope), "--fail-on", "medium").returncode, 1)
        self.assertEqual(self.run_cli("scan", "--scope", str(self.scope), "--fail-on", "high").returncode, 0)
        self.scope_data["authorized"] = False
        self.save_scope()
        self.assertEqual(self.run_cli("scan", "--scope", str(self.scope)).returncode, 2)

    def test_output_is_exclusive_and_outside_scope(self):
        output = self.base / "report.json"
        args = ("scan", "--scope", str(self.scope), "--output", str(output))
        self.assertEqual(self.run_cli(*args).returncode, 0)
        self.assertEqual(json.loads(output.read_text())["schema_version"], 1)
        self.assertEqual(self.run_cli(*args).returncode, 2)
        self.assertEqual(self.run_cli("scan", "--scope", str(self.scope), "--output", str(self.root / "report.json")).returncode, 2)

    def test_installer_all_adapters_and_idempotency(self):
        agents = ["codex", "antigravity", "claude", "opencode"]
        plan = install(self.root, agents, dry_run=True)
        self.assertEqual(len(plan), 12)  # Codex and Antigravity share one location.
        self.assertFalse((self.root / ".agents").exists())
        self.assertEqual(install(self.root, agents), plan)
        self.assertEqual(install(self.root, agents), plan)
        for item in plan:
            text = Path(item).read_text()
            self.assertTrue(text.startswith("---\nname: bhx-"))
            self.assertIn("\ndescription: ", text)

    def test_installer_collision_preflight(self):
        existing = self.root / ".claude/skills/bhx-report/SKILL.md"
        existing.parent.mkdir(parents=True)
        existing.write_text("user content")
        with self.assertRaises(ValueError):
            install(self.root, ["codex", "claude"])
        self.assertEqual(existing.read_text(), "user content")
        self.assertFalse((self.root / ".agents").exists())

    def test_installer_rejects_symlink(self):
        outside = self.base / "external"
        outside.mkdir()
        try:
            (self.root / ".agents").symlink_to(outside, target_is_directory=True)
        except OSError as error:
            self.skipTest(f"OS does not allow symlinks: {error}")
        with self.assertRaises(ValueError):
            install(self.root, ["codex"])
        self.assertEqual(list(outside.iterdir()), [])

    def test_js_candidates(self):
        self.write("app.ts", "el.innerHTML = input;\neval(input);\n")
        self.assertEqual(len(audit(self.scope)["findings"]), 2)

    def test_markdown_escapes_untrusted_markup(self):
        self.write("a.py", "eval('1')")
        report = audit(self.scope)
        report["findings"][0]["remediation"] = "[click](https://example.com) <script>alert(1)</script>"
        rendered = markdown(report)
        self.assertNotIn("[click]", rendered)
        self.assertNotIn("<script>", rendered)

    def test_installer_file_in_directory_position(self):
        (self.root / ".agents").write_text("preserve")
        with self.assertRaises(ValueError):
            install(self.root, ["codex"])
        self.assertEqual((self.root / ".agents").read_text(), "preserve")

    def test_link_directory_reported_without_traversal(self):
        self.write("linked/a.py", "eval('1')")
        original = Path.is_symlink
        with patch.object(Path, "is_symlink", lambda p: p.name == "linked" or original(p)):
            report = audit(self.scope)
        self.assertEqual(report["files_checked"], 0)
        self.assertEqual(report["skipped_or_incomplete"][0]["reason"], "directory link/outside scope")

    def test_invalid_scope_json_cli(self):
        self.scope.write_text("{")
        result = self.run_cli("scan", "--scope", str(self.scope))
        self.assertEqual(result.returncode, 2)
        self.assertIn("BugHunter-X error", result.stderr)


if __name__ == "__main__":
    unittest.main()
