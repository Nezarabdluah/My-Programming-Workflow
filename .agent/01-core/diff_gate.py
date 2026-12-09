"""AOS v9.0 Diff Gate — Deterministic Layer 2 Enforcement.

Verifies actual Git-modified files against the active Task Contract's
affected_areas, sensitive-path risk flags, OWASP ASI06 governance-file
protection, dependency supply-chain manifests (OWASP A03), and secret leaks.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(".")
DEFAULT_TASK = ROOT / ".agent/task-contracts/current.json"

EPHEMERAL_PREFIXES = (
    ".agent/evidence/",
    ".agent/task-contracts/",
    ".agent/backups/",
)

GOVERNANCE_PROTECTED_PREFIXES = (
    ".agent/01-core/",
    ".agent/hooks/",
    ".agent/governance/",
    ".claude/",
    ".cursor/rules/",
    ".windsurf/rules/",
)

GOVERNANCE_PROTECTED_FILES = {
    "AGENTS.md",
    "CLAUDE.md",
    ".cursorrules",
    ".windsurfrules",
    ".github/copilot-instructions.md",
    ".agent/AGENTS.md",
    ".agent/aos.py",
    ".agent/install.py",
    ".agent/bootstrap.py",
}

SECURITY_PATH_RE = re.compile(
    r"(^|/)\.env(\.|$)|(^|/)(auth|oauth|jwt|rbac|acl|security|secrets?|credentials?|permissions?)(/|\.|$)",
    re.IGNORECASE,
)

MIGRATION_PATH_RE = re.compile(
    r"(^|/)(migrations?|alembic|prisma|drizzle)(/|$)|schema\.sql$|schema\.prisma$",
    re.IGNORECASE,
)

PRODUCTION_PATH_RE = re.compile(
    r"(^|/)\.github/workflows/|(^|/)Dockerfile|(^|/)docker-compose|(^|/)(k8s|helm|terraform|infra)(/|$)",
    re.IGNORECASE,
)

DEPENDENCY_MANIFEST_RE = re.compile(
    r"(^|/)(package\.json|package-lock\.json|pnpm-lock\.yaml|yarn\.lock|bun\.lock|requirements.*\.txt|pyproject\.toml|poetry\.lock|go\.mod|go\.sum|Cargo\.toml|Cargo\.lock|pom\.xml|build\.gradle(\.kts)?|.*\.csproj)$",
    re.IGNORECASE,
)

SECRET_PATTERNS = [
    ("aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github_pat", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b")),
    ("openai_or_api_key", re.compile(r"\bsk-(?:proj-|live-|test-)?[A-Za-z0-9_-]{24,}\b")),
    ("google_api_key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("private_key_block", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY-----")),
]


class DiffGateError(ValueError):
    pass


def _norm(path: str) -> str:
    cleaned = path.replace("\\", "/")
    while cleaned.startswith("./"):
        cleaned = cleaned[2:]
    return cleaned.lstrip("/").rstrip("/")


def _matches_area(file_path: str, areas: list[str]) -> bool:
    norm_file = _norm(file_path)
    for area in areas:
        norm_area = _norm(area)
        if not norm_area:
            continue
        if norm_area in {"*", "."}:
            return True
        if norm_file == norm_area or norm_file.startswith(norm_area + "/"):
            return True
    return False


def _is_ephemeral(file_path: str) -> bool:
    norm_file = _norm(file_path)
    if any(norm_file.startswith(prefix) for prefix in EPHEMERAL_PREFIXES):
        return True
    parts = norm_file.split("/")
    if "__pycache__" in parts or norm_file.endswith((".pyc", ".pyo")):
        return True
    return False


def _is_governance_protected(file_path: str) -> bool:
    norm_file = _norm(file_path)
    if norm_file in GOVERNANCE_PROTECTED_FILES:
        return True
    return any(norm_file.startswith(prefix) for prefix in GOVERNANCE_PROTECTED_PREFIXES)


SAFE_GIT_REF_RE = re.compile(r"^[A-Za-z0-9._/~^@{}-]+$")


def _validate_git_ref(ref: str) -> str:
    cleaned = ref.strip()
    if not cleaned or cleaned.startswith("-") or not SAFE_GIT_REF_RE.match(cleaned):
        raise DiffGateError(f"Invalid git reference: {ref!r}")
    return cleaned


def detect_git_changed_files(root: Path = ROOT, base_ref: str | None = None) -> list[str]:
    """Return modified/untracked files relative to repo root."""
    files: set[str] = set()
    validated_ref = _validate_git_ref(base_ref) if base_ref else None
    try:
        if validated_ref:
            proc = subprocess.run(
                ["git", "diff", "--name-only", validated_ref, "--"],
                cwd=root,
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
            if proc.returncode == 0:
                for line in proc.stdout.splitlines():
                    if line.strip():
                        files.add(_norm(line.strip()))
        status = subprocess.run(
            ["git", "status", "--porcelain", "-uall"],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        if status.returncode == 0:
            for line in status.stdout.splitlines():
                if len(line) < 4:
                    continue
                entry = line[3:].strip()
                if " -> " in entry:
                    entry = entry.split(" -> ", 1)[1].strip()
                if entry:
                    files.add(_norm(entry.strip('"')))
    except Exception:
        return []
    return sorted(files)


def scan_text_for_secrets(text: str, source: str = "<diff>") -> list[dict]:
    findings: list[dict] = []
    for line_no, line in enumerate(text.splitlines(), 1):
        # Ignore documentation examples explicitly marked as example/placeholder
        lower = line.lower()
        if "example" in lower or "placeholder" in lower or "redacted" in lower:
            continue
        for rule_name, pattern in SECRET_PATTERNS:
            if pattern.search(line):
                findings.append({
                    "rule": rule_name,
                    "source": source,
                    "line": line_no,
                })
    return findings


def evaluate_diff(
    task: dict,
    changed_files: list[str],
    *,
    diff_text: str | None = None,
    root: Path = ROOT,
    scan_files: bool = False,
) -> dict:
    """Evaluate actual changed files against task scope, risks, ASI06, and secrets."""
    if not isinstance(task, dict):
        raise DiffGateError("task contract must be an object")

    affected_areas = task.get("affected_areas", [])
    classification = task.get("classification", "simple")
    risk = task.get("risk", {}) if isinstance(task.get("risk"), dict) else {}
    approval = task.get("approval", {}) if isinstance(task.get("approval"), dict) else {}

    normalized_files = [_norm(f) for f in changed_files if isinstance(f, str) and f.strip()]
    violations: list[dict] = []
    warnings: list[dict] = []
    dependency_manifests: list[str] = []

    for path in normalized_files:
        if _is_ephemeral(path):
            continue

        # 1. Scope drift check
        if affected_areas and not _matches_area(path, affected_areas):
            violations.append({
                "code": "OUT_OF_SCOPE",
                "path": path,
                "message": f"Modified file '{path}' is outside declared affected_areas.",
            })

        # 2. Secret env files directly modified (except .env.example)
        base_name = Path(path).name.lower()
        if base_name.startswith(".env") and base_name != ".env.example":
            violations.append({
                "code": "SENSITIVE_ENV_FILE",
                "path": path,
                "message": f"Direct modification of environment secret file '{path}' is blocked.",
            })

        # 3. Security boundary path requires security_boundary risk
        if SECURITY_PATH_RE.search(path) and base_name != ".env.example":
            if risk.get("security_boundary") is not True:
                violations.append({
                    "code": "UNDECLARED_SECURITY_BOUNDARY",
                    "path": path,
                    "message": f"Security-sensitive path '{path}' requires risk.security_boundary=true.",
                })

        # 4. Data migration/schema path requires data_migration risk
        if MIGRATION_PATH_RE.search(path):
            if risk.get("data_migration") is not True:
                violations.append({
                    "code": "UNDECLARED_DATA_MIGRATION",
                    "path": path,
                    "message": f"Database schema/migration path '{path}' requires risk.data_migration=true.",
                })

        # 5. Production/CI path requires production_change risk or sensitive classification
        if PRODUCTION_PATH_RE.search(path):
            if risk.get("production_change") is not True and classification != "sensitive":
                violations.append({
                    "code": "UNDECLARED_PRODUCTION_CHANGE",
                    "path": path,
                    "message": f"Production/CI path '{path}' requires risk.production_change=true or sensitive classification.",
                })

        # 6. OWASP ASI06: Agent governance/steering files require human-approved sensitive task
        if _is_governance_protected(path):
            is_human_approved = (
                classification == "sensitive"
                and approval.get("provenance") == "human"
                and approval.get("status") == "approved"
            )
            if not is_human_approved:
                violations.append({
                    "code": "ASI06_GOVERNANCE_PROTECTION",
                    "path": path,
                    "message": (
                        f"Agent governance/steering file '{path}' requires a sensitive "
                        "task with explicit human approval (OWASP ASI06)."
                    ),
                })

        # 7. OWASP A03: Supply-chain dependency manifest changes
        if DEPENDENCY_MANIFEST_RE.search(path):
            dependency_manifests.append(path)
            warnings.append({
                "code": "A03_DEPENDENCY_MANIFEST_CHANGED",
                "path": path,
                "message": f"Dependency manifest '{path}' changed — verify pinned versions & vulnerability scan.",
            })

    # 8. Secret scanning
    secret_findings: list[dict] = []
    if diff_text:
        added_lines = "\n".join(
            line[1:] for line in diff_text.splitlines()
            if line.startswith("+") and not line.startswith("+++")
        )
        secret_findings.extend(scan_text_for_secrets(added_lines, source="git_diff"))
    elif scan_files:
        for path in normalized_files:
            if _is_ephemeral(path):
                continue
            full = root / path
            if full.exists() and full.is_file() and full.stat().st_size <= 250_000:
                try:
                    content = full.read_text(encoding="utf-8", errors="ignore")
                except OSError:
                    continue
                secret_findings.extend(scan_text_for_secrets(content, source=path))

    for finding in secret_findings:
        violations.append({
            "code": "SECRET_LEAK_DETECTED",
            "path": finding["source"],
            "message": f"Potential secret ({finding['rule']}) detected at {finding['source']}:{finding['line']}.",
        })

    status = "BLOCKED" if violations else "PASS"
    return {
        "status": status,
        "task_id": task.get("task_id"),
        "checked_files": normalized_files,
        "dependency_manifests_changed": dependency_manifests,
        "violations": violations,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate AOS Diff Gate against git changes")
    parser.add_argument("--task", default=str(DEFAULT_TASK))
    parser.add_argument("--base", default=None, help="Optional git base ref for diff")
    parser.add_argument("--files", nargs="*", default=None, help="Explicit changed files list")
    parser.add_argument("--scan-files", action="store_true", help="Scan changed files for secrets")
    args = parser.parse_args()

    task_path = Path(args.task)
    if not task_path.exists():
        print(json.dumps({"status": "FAIL", "error": f"Missing task contract: {task_path}"}, indent=2))
        return 1

    try:
        task = json.loads(task_path.read_text(encoding="utf-8"))
        changed = args.files if args.files is not None else detect_git_changed_files(ROOT, args.base)
        diff_text = None
        if args.files is None and changed:
            git_cmd = (
                ["git", "diff", _validate_git_ref(args.base), "--"]
                if args.base
                else ["git", "diff"]
            )
            proc = subprocess.run(
                git_cmd,
                cwd=ROOT,
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
            if proc.returncode == 0:
                diff_text = proc.stdout
        result = evaluate_diff(
            task,
            changed,
            diff_text=diff_text,
            root=ROOT,
            scan_files=args.scan_files,
        )
    except Exception as exc:
        print(json.dumps({"status": "FAIL", "error": str(exc)}, indent=2))
        return 1

    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
