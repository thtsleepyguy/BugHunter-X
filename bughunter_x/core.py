"""Local-only checks. Never imports, builds, or executes audited project code."""
import ast
import fnmatch
import hashlib
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

IGNORED = {".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build", ".agents", ".agent", ".claude", ".opencode"}
MAX_BYTES = 1_000_000


def load_scope(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if type(data.get("schema_version")) is not int or data["schema_version"] != 1 or data.get("authorized") is not True:
        raise ValueError("Scope must have schema_version=1 and authorized=true")
    for key in ("authorized_by", "purpose", "root", "expires"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise ValueError(f"Scope requires {key}")
    expiry = datetime.fromisoformat(data["expires"].replace("Z", "+00:00"))
    if expiry.tzinfo is None or expiry <= datetime.now(timezone.utc):
        raise ValueError("Scope expiry must be a future timezone-aware timestamp")
    if not Path(data["root"]).is_absolute():
        raise ValueError("Scope root must be absolute")
    root = Path(data["root"]).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Scope root must be a directory")
    for key, default in (("include", ["*"]), ("exclude", [])):
        data.setdefault(key, default)
        if not isinstance(data[key], list) or not data[key] or not all(isinstance(x, str) and x for x in data[key]):
            if key == "exclude" and data[key] == []:
                continue
            raise ValueError(f"{key} must be a list of nonempty glob strings")
    data["root"] = str(root)
    return data


def scoped_files(scope, skipped):
    root = Path(scope["root"])
    def walk_error(error):
        raise ValueError(f"Cannot enumerate scope: {error.strerror}")
    for base, dirs, names in os.walk(root, followlinks=False, onerror=walk_error):
        # Windows junctions and Unix symlinks must not extend the authorized root.
        accepted_dirs = []
        for directory in sorted(dirs):
            child = Path(base)/directory
            if directory in IGNORED:
                continue
            if child.is_symlink() or getattr(child, "is_junction", lambda: False)() or not child.resolve().is_relative_to(root):
                skipped.append({"path": child.relative_to(root).as_posix(), "reason": "directory link/outside scope"})
                continue
            accepted_dirs.append(directory)
        dirs[:] = accepted_dirs
        for name in sorted(names):
            path = Path(base)/name
            rel = path.relative_to(root).as_posix()
            if not any(fnmatch.fnmatchcase(rel, p) for p in scope["include"]):
                continue
            if any(fnmatch.fnmatchcase(rel, p) for p in scope["exclude"]):
                continue
            if path.is_symlink() or not path.resolve().is_relative_to(root):
                skipped.append({"path": rel, "reason": "link/outside scope"})
                continue
            if path.stat().st_size > MAX_BYTES:
                skipped.append({"path": rel, "reason": "over 1 MB limit"})
                continue
            yield path, rel


def finding(rule, path, line, title, cwe, remediation, severity="medium"):
    return {"id": hashlib.sha256(f"{rule}:{path}:{line}".encode()).hexdigest()[:16],
            "rule": rule, "path": path, "line": line, "title": title, "cwe": cwe,
            "severity": severity, "confidence": "medium", "status": "needs-review",
            "evidence": "Static pattern at the indicated location; source text omitted to prevent secret disclosure.",
            "remediation": remediation}


def source_checks(text, rel, warnings):
    results = []
    if rel.endswith(".py"):
        try:
            tree = ast.parse(text)
        except SyntaxError:
            warnings.append({"path": rel, "reason": "Python syntax error; AST checks incomplete"})
            tree = ast.Module(body=[], type_ignores=[])
        aliases = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                aliases.update({a.asname or a.name: a.name for a in node.names})
            elif isinstance(node, ast.ImportFrom):
                aliases.update({a.asname or a.name: f"{node.module}.{a.name}" for a in node.names})
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            name = ast.unparse(node.func)
            first, *rest = name.split(".")
            name = ".".join([aliases.get(first, first)] + rest)
            if name in {"eval", "exec", "builtins.eval", "builtins.exec"}:
                results.append(finding("PY-DYNAMIC-CODE", rel, node.lineno, "Dynamic code execution", "CWE-95", "Replace dynamic evaluation with explicit parsing and allowlisted operations."))
            if name in {"pickle.load", "pickle.loads"}:
                results.append(finding("PY-PICKLE", rel, node.lineno, "Unsafe deserialization candidate", "CWE-502", "Use a data-only format; establish whether input crosses a trust boundary."))
            if name.startswith("subprocess.") and any(k.arg == "shell" and isinstance(k.value, ast.Constant) and k.value.value is True for k in node.keywords):
                results.append(finding("PY-SHELL", rel, node.lineno, "Shell execution candidate", "CWE-78", "Use an argument list with shell=False; trace attacker-controlled arguments."))
    if Path(rel).suffix in {".js", ".jsx", ".ts", ".tsx"}:
        for n, line in enumerate(text.splitlines(), 1):
            if re.search(r"\b(?:eval\s*\(|innerHTML\s*=)", line):
                results.append(finding("JS-INJECTION", rel, n, "Dynamic content injection candidate", "CWE-94" if "eval" in line else "CWE-79", "Trace input provenance; use safe parsing or textContent and context-appropriate encoding."))
    for n, line in enumerate(text.splitlines(), 1):
        if re.search(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----", line) or re.search(r"\b(?:api[_-]?key|secret|password|token)\b\s*[:=]\s*['\"][^'\"\s]{12,}['\"]", line, re.I):
            results.append(finding("SECRET-CANDIDATE", rel, n, "Potential embedded credential (redacted)", "CWE-798", "Verify privately; revoke real exposed credentials and load replacements from a secret manager.", "high"))
    return results


def dependencies(text, rel, warnings):
    items = []
    if Path(rel).name == "requirements.txt":
        for n, line in enumerate(text.splitlines(), 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            match = re.fullmatch(r"([A-Za-z0-9_.-]+)==([A-Za-z0-9_.+!-]+)(?:\s+#.*)?", line)
            if match:
                items.append({"ecosystem": "PyPI", "name": re.sub(r"[-_.]+", "-", match[1]).lower(), "version": match[2], "path": rel, "line": n})
            else:
                warnings.append({"path": rel, "line": n, "reason": "Requirement not an exact supported pin; advisory coverage incomplete"})
    elif Path(rel).name == "package-lock.json":
        data = json.loads(text)
        packages = data.get("packages")
        if not isinstance(packages, dict):
            warnings.append({"path": rel, "reason": "Only npm lockfile v2/v3 packages inventory is supported"})
            return []
        for location, package in sorted(packages.items()):
            if "node_modules/" in location and isinstance(package, dict):
                name = package.get("name") or location.rsplit("node_modules/", 1)[1]
                version = package.get("version")
                if isinstance(name, str) and isinstance(version, str):
                    items.append({"ecosystem": "npm", "name": name, "version": version, "path": rel, "line": 1})
    return items


def audit(scope_path, advisory_path=None):
    scope = load_scope(scope_path)
    skipped, findings, inventory = [], [], []
    count = 0
    for path, rel in scoped_files(scope, skipped):
        try:
            raw = path.read_bytes()
            if len(raw) > MAX_BYTES:
                skipped.append({"path": rel, "reason": "over 1 MB limit"})
                continue
            if b"\x00" in raw:
                skipped.append({"path": rel, "reason": "binary"})
                continue
            text = raw.decode("utf-8")
        except (OSError, UnicodeError):
            skipped.append({"path": rel, "reason": "unreadable/non-UTF-8"})
            continue
        count += 1
        findings.extend(source_checks(text, rel, skipped))
        try:
            inventory.extend(dependencies(text, rel, skipped))
        except (ValueError, TypeError, AttributeError):
            skipped.append({"path": rel, "reason": "invalid dependency manifest"})
    advisory_status = "not-run: no advisory snapshot supplied"
    if advisory_path:
        data = json.loads(Path(advisory_path).read_text(encoding="utf-8"))
        if not isinstance(data, dict) or data.get("schema_version") != 1 or not isinstance(data.get("advisories"), list):
            raise ValueError("Invalid advisory snapshot")
        for advisory in data["advisories"]:
            if not isinstance(advisory, dict) or not all(isinstance(advisory.get(k), str) and advisory[k] for k in ("id", "ecosystem", "name", "version", "remediation")):
                raise ValueError("Advisories require id, ecosystem, name, version, remediation strings")
            for dep in inventory:
                if all(dep[k] == advisory[k] for k in ("ecosystem", "name", "version")):
                    item = finding("DEP-EXACT-MATCH", dep["path"], dep["line"], "Dependency matches supplied advisory", "CWE-1395", advisory["remediation"], "high")
                    item.update(advisory_id=advisory["id"], dependency=dict(dep))
                    item["id"] = hashlib.sha256((item["id"] + advisory["id"] + dep["name"] + dep["version"]).encode()).hexdigest()[:16]
                    findings.append(item)
        advisory_status = "exact-version snapshot checked; freshness/completeness not verified"
    return {"schema_version": 1, "tool": "BugHunter-X", "version": "0.1.0", "generated_at": datetime.now(timezone.utc).isoformat(),
            "scope": scope, "files_checked": count, "findings": findings, "dependencies": inventory,
            "advisory_status": advisory_status, "skipped_or_incomplete": skipped,
            "limitations": "Heuristic candidates, not confirmed vulnerabilities. No data-flow analysis or live advisory lookup. No project code was executed."}


def markdown(report):
    # Untrusted paths and advisory text must remain inert in rendered reports.
    import html
    def safe(value):
        escaped = html.escape(str(value)).replace("\n", " ").replace("\r", " ")
        for character in "\\`*_{}[]()#!|":
            escaped = escaped.replace(character, f"&#{ord(character)};")
        return escaped
    lines = ["# BugHunter-X security review", "", f"Files checked: {report['files_checked']}", "", safe(report["limitations"]), "", "Dependency checks: " + safe(report["advisory_status"]), ""]
    for item in report["findings"]:
        lines += [f"## {safe(item['severity']).upper()}: {safe(item['title'])}", "",
                  f"Location: `{safe(item['path'])}:{item['line']}` | {safe(item['cwe'])} | needs-review", "",
                  safe(item["evidence"]), "", "Remediation: " + safe(item["remediation"]), ""]
    lines += ["## Coverage gaps", "", "```json", json.dumps(report["skipped_or_incomplete"], ensure_ascii=True, indent=2).replace("`", "\\u0060"), "```", ""]
    return "\n".join(lines)
