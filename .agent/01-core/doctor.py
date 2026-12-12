"""AOS v9.0 Doctor — Init Fossilization, Drift & Wiring Diagnostics.

Detects:
  1. Adapter drift across AGENTS.md, CLAUDE.md, Cursor, Windsurf, Copilot, and Hooks
  2. Stale area_capability_rules prefixes in project.json that no longer exist on disk
  3. Unwired constitutions in 05-references/books/constitutions/
  4. Incomplete 114-lesson coverage in knowledge-traceability.json
  5. Missing Technology Profile files or empty project commands
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(".")
CORE_DIR = Path(__file__).resolve().parent


def _load(name: str):
    import importlib.util

    path = CORE_DIR / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"aos_doc_{name}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_doctor(root: Path = ROOT) -> dict:
    issues: list[dict] = []
    warnings: list[dict] = []

    # 1. Adapter drift check
    adapter_sync = _load("adapter_sync")
    adapter_report = adapter_sync.check_adapters(root)
    if adapter_report["status"] != "PASS":
        for item in adapter_report["drifted"]:
            issues.append({
                "check": "adapter_drift",
                "path": item["path"],
                "message": f"Adapter drift ({item['reason']}): run `python .agent/aos.py sync`.",
            })

    # 2. Project profile & Init Fossilization check
    project_path = root / ".agent/profiles/project.json"
    if not project_path.exists():
        issues.append({
            "check": "project_profile",
            "path": ".agent/profiles/project.json",
            "message": "Missing project.json profile.",
        })
    else:
        project = json.loads(project_path.read_text(encoding="utf-8"))
        for rule in project.get("area_capability_rules", []):
            prefix = rule.get("prefix", "")
            if prefix and not (root / prefix).exists():
                warnings.append({
                    "check": "init_fossilization",
                    "path": prefix,
                    "message": f"Stale area_capability_rules prefix '{prefix}' does not exist on disk.",
                })
        for profile_id in project.get("technology_profiles", []):
            pfile = root / f".agent/profiles/technology/{profile_id}.json"
            if not pfile.exists():
                issues.append({
                    "check": "missing_tech_profile",
                    "path": str(pfile),
                    "message": f"Technology profile '{profile_id}' referenced in project.json is missing.",
                })

    # 3. Constitution 100% wiring check
    cmap_path = root / ".agent/01-core/context-map.json"
    const_dir = root / ".agent/05-references/books/constitutions"
    if cmap_path.exists() and const_dir.exists():
        cmap = json.loads(cmap_path.read_text(encoding="utf-8"))
        wired_paths = {
            r.get("path")
            for cap in cmap.get("capabilities", {}).values()
            for r in cap.get("resources", [])
        }
        for cfile in sorted(const_dir.glob("*.md")):
            rel = f".agent/05-references/books/constitutions/{cfile.name}"
            if rel not in wired_paths:
                issues.append({
                    "check": "unwired_constitution",
                    "path": rel,
                    "message": f"Constitution '{rel}' is not wired in context-map.json.",
                })

    # 4. 114-lesson traceability ledger check
    ledger_path = root / ".agent/05-references/books/knowledge-traceability.json"
    if ledger_path.exists():
        ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
        lessons = ledger.get("lessons", {})
        missing = [f"L{n:03d}" for n in range(1, 115) if f"L{n:03d}" not in lessons]
        if missing:
            issues.append({
                "check": "knowledge_traceability",
                "path": ".agent/05-references/books/knowledge-traceability.json",
                "message": f"Missing lessons in traceability ledger: {', '.join(missing[:10])}",
            })
    else:
        issues.append({
            "check": "knowledge_traceability",
            "path": ".agent/05-references/books/knowledge-traceability.json",
            "message": "Missing 1:1 knowledge-traceability.json ledger.",
        })

    # 5. Runtime hooks check
    for hook in (".agent/hooks/pre_tool_guard.py", ".agent/hooks/stop_gate.py"):
        if not (root / hook).exists():
            issues.append({
                "check": "missing_hook",
                "path": hook,
                "message": f"Missing runtime enforcement hook: {hook}",
            })

    # 6. Model-neutrality check across normative rules
    import re

    model_pattern = re.compile(
        r"\b(gpt-\d[a-z0-9.-]*|claude-\d[a-z0-9.-]*|sonnet|opus|haiku|gemini-\d[a-z0-9.-]*|o[134]-(?:mini|pro)|deepseek-[rv]\d|llama-\d|mistral-\d|qwen-\d)\b",
        re.IGNORECASE,
    )
    for rel_dir in (".agent/01-core", ".agent/02-rules", ".agent/03-workflows", ".agent/05-references/books/constitutions"):
        target_dir = root / rel_dir
        if not target_dir.exists():
            continue
        for md_file in sorted(target_dir.rglob("*.md")):
            text = md_file.read_text(encoding="utf-8", errors="ignore")
            hits = sorted(set(m.group(0) for m in model_pattern.finditer(text)))
            if hits:
                issues.append({
                    "check": "model_neutrality",
                    "path": md_file.relative_to(root).as_posix(),
                    "message": f"Hardcoded AI model name(s) found in normative rule: {', '.join(hits)}",
                })

    status = "HEALTHY" if not issues else "ISSUES_FOUND"
    return {
        "status": status,
        "issues_count": len(issues),
        "warnings_count": len(warnings),
        "issues": issues,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run AOS Doctor diagnostics")
    parser.add_argument("--root", default=str(ROOT))
    args = parser.parse_args()
    report = run_doctor(Path(args.root))
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["status"] == "HEALTHY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
