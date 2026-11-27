"""Run the actual no-Python installers against isolated project fixtures."""
import os
import base64
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ("bhx-dependencies", "bhx-remediation", "bhx-report", "bhx-source-review")


class BootstrapContract:
    engine = None
    kind = None

    def setUp(self):
        if not self.engine:
            self.skipTest(f"{self.kind} shell unavailable")
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.project = self.base / "project with [spaces]"
        self.project.mkdir()
        self.source = self.base / "source"
        shutil.copytree(ROOT / "bughunter_x/skills", self.source / "bughunter_x/skills")

    def run_installer(self, agents=(), dry_run=False, default_project=False):
        if self.kind == "PowerShell":
            arguments = [str(ROOT / "install.ps1"), "-SourcePath", str(self.source)]
            if not default_project:
                arguments += ["-Project", str(self.project)]
            if agents:
                # -File can take one named adapter or 'all'; repeat/all tested separately.
                arguments += ["-Agent", agents[0]]
            if dry_run:
                arguments += ["-DryRun"]
            def literal(value):
                return "'" + value.replace("'", "''") + "'"
            # Simulate a user opening a folder with Set-Location. Windows PowerShell
            # startup can misread bracket characters in the inherited cwd.
            switches = {"-SourcePath", "-Project", "-Agent", "-DryRun"}
            script = "Set-Location -LiteralPath " + literal(str(self.project)) + "; & " + " ".join(a if a in switches else literal(a) for a in arguments)
            command = [self.engine, "-NoProfile", "-ExecutionPolicy", "Bypass", "-EncodedCommand", base64.b64encode(script.encode("utf-16le")).decode("ascii")]
        else:
            command = [self.engine, str(ROOT / "install.sh").replace("\\", "/"), "--source", str(self.source).replace("\\", "/")]
            if not default_project:
                command += ["--project", str(self.project).replace("\\", "/")]
            for agent in agents:
                command += ["--agent", agent]
            if dry_run:
                command += ["--dry-run"]
        return subprocess.run(command, cwd=self.project, text=True, capture_output=True, timeout=45)

    def assert_skills(self, directory):
        for skill in SKILLS:
            installed = self.project / directory / skill / "SKILL.md"
            expected = (self.source / "bughunter_x/skills" / skill / "SKILL.md").read_text(encoding="utf-8")
            self.assertEqual(installed.read_text(encoding="utf-8"), expected)

    def test_install_default_current_folder_and_repeat(self):
        first = self.run_installer(default_project=True)
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assert_skills(".agents/skills")
        self.assertFalse((self.project / ".claude").exists())
        original = {str(p): p.stat().st_mtime_ns for p in self.project.rglob("SKILL.md")}
        second = self.run_installer(default_project=True)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(original, {str(p): p.stat().st_mtime_ns for p in self.project.rglob("SKILL.md")})

    def test_all_adapters(self):
        result = self.run_installer(["all"])
        self.assertEqual(result.returncode, 0, result.stderr)
        for directory in (".agents/skills", ".claude/skills", ".opencode/skills"):
            self.assert_skills(directory)
        self.assertEqual(len(list(self.project.rglob("SKILL.md"))), 12)

    def test_only_selected_agent(self):
        result = self.run_installer(["claude"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assert_skills(".claude/skills")
        self.assertFalse((self.project / ".agents").exists())

    def test_preview_does_not_write(self):
        result = self.run_installer(["all"], dry_run=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(list(self.project.iterdir()), [])

    def test_conflict_aborts_before_other_adapters_are_created(self):
        existing = self.project / ".claude/skills/bhx-report/SKILL.md"
        existing.parent.mkdir(parents=True)
        existing.write_text("preserve my edits", encoding="utf-8")
        result = self.run_installer(["all"])
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(existing.read_text(), "preserve my edits")
        self.assertFalse((self.project / ".agents").exists())
        self.assertFalse((self.project / ".opencode").exists())

    def test_tampered_download_fails_before_writing(self):
        (self.source / "bughunter_x/skills/bhx-report/SKILL.md").write_text("tampered", encoding="utf-8")
        result = self.run_installer()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Integrity check failed", result.stdout + result.stderr)
        self.assertEqual(list(self.project.iterdir()), [])

    def test_invalid_agent(self):
        result = self.run_installer(["invalid-agent"])
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(list(self.project.iterdir()), [])

    def test_non_directory_parent(self):
        blocked = self.project / ".agents"
        blocked.write_text("preserve", encoding="utf-8")
        result = self.run_installer()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(blocked.read_text(), "preserve")
        self.assertEqual(len(list(self.project.iterdir())), 1)

    def test_link_parent_rejected(self):
        outside = self.base / "outside"
        outside.mkdir()
        try:
            (self.project / ".agents").symlink_to(outside, target_is_directory=True)
        except OSError as error:
            self.skipTest(f"OS does not permit symlink creation: {error}")
        result = self.run_installer()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(list(outside.iterdir()), [])


class PowerShellBootstrapTests(BootstrapContract, unittest.TestCase):
    kind = "PowerShell"
    engine = shutil.which("powershell") if os.name == "nt" else shutil.which("pwsh")


class UnixBootstrapTests(BootstrapContract, unittest.TestCase):
    kind = "POSIX"
    engine = os.environ.get("BHX_TEST_SH") or (shutil.which("sh") if os.name != "nt" else None)


if __name__ == "__main__":
    unittest.main()
