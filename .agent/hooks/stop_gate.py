"""AOS v9.0 Stop / Pre-Commit Verification Gate Hook.

Prevents an agent or commit from finalizing when:
  1. Diff Gate detects out-of-scope edits, undeclared sensitive risks, ASI06 violations, or secret leaks.
  2. Non-trivial source changes exist without fresh passing Evidence in `.agent/evidence/current.json`.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(".")
CORE_DIR = Path(__file__).resolve().parent.parent / "01-core"


def _load(name: str):
    import importlib.util

    path = CORE_DIR / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"aos_hook_{name}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def evaluate_stop_gate(
    *,
    root: Path = ROOT,
    require_evidence: bool = False,
) -> dict:
    loader = _load("core_loader")
    diff_gate = _load("diff_gate")

    task_path = loader.resolve_task_contract_path(root)
    if not task_path.exists():
        return {"status": "PASS", "reason": "No active task contract found."}

    task = json.loads(task_path.read_text(encoding="utf-8"))
    changed = diff_gate.detect_git_changed_files(root)
    if not changed:
        return {"status": "PASS", "reason": "Working tree clean; nothing to gate."}

    diff_result = diff_gate.evaluate_diff(task, changed, root=root, scan_files=True)
    if diff_result["status"] != "PASS":
        return {
            "status": "BLOCKED",
            "reason": "Diff Gate violations detected before completion.",
            "diff_gate": diff_result,
        }

    if require_evidence and task.get("classification") in {"medium", "sensitive"}:
        evidence_path = loader.resolve_evidence_path(root)
        if not evidence_path.exists():
            return {
                "status": "BLOCKED",
                "reason": "Missing executable evidence bundle for medium/sensitive task.",
            }
        bundle = json.loads(evidence_path.read_text(encoding="utf-8"))
        if bundle.get("task_id") != task.get("task_id"):
            return {
                "status": "BLOCKED",
                "reason": (
                    f"Evidence bundle task_id ({bundle.get('task_id')!r}) does not match "
                    f"active task ({task.get('task_id')!r}). Re-run verification checks."
                ),
            }
        checks = {c.get("check"): c for c in bundle.get("checks", [])}
        required = task.get("verification", [])
        missing = [c for c in required if c not in checks]
        failed = [c for c in required if c in checks and checks[c].get("status") != "PASS"]
        if missing or failed:
            return {
                "status": "BLOCKED",
                "reason": f"Incomplete/failing verification evidence (missing={missing}, failed={failed}).",
            }

    return {"status": "PASS", "reason": "Stop/Pre-Commit gate cleared.", "checked_files": changed}


def main() -> int:
    require_evidence = "--require-evidence" in sys.argv
    result = evaluate_stop_gate(require_evidence=require_evidence)
    if result["status"] != "PASS":
        sys.stderr.write(json.dumps(result, indent=2) + "\n")
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
