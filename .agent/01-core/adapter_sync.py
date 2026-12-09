"""AOS v9.0 Zero-Drift Adapter & Hook Synchronizer.

Generates and verifies all AI coding tool adapters and runtime hooks from a
single canonical source of truth (.agent/VERSION + boot-manifest contract):
  - AGENTS.md
  - CLAUDE.md
  - .cursorrules
  - .cursor/rules/aos.mdc
  - .windsurfrules
  - .windsurf/rules/aos.md
  - .github/copilot-instructions.md
  - .claude/settings.json (PreToolUse + Stop hooks)
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(".")


def read_aos_version(root: Path = ROOT) -> str:
    version_path = root / ".agent/VERSION"
    if not version_path.exists():
        return "9.0.0"
    text = version_path.read_text(encoding="utf-8")
    match = re.search(r"^aos_version:\s*([^\s]+)\s*$", text, re.MULTILINE)
    return match.group(1) if match else "9.0.0"


def render_adapters(version: str) -> dict[str, str]:
    label = f"v{version}"
    agents_md = f"""<!-- AOS-MANAGED-ADAPTER -->
# AGENTS.md — Agent Entry Point (AOS {label})

> Read `.agent/01-core/boot-manifest.md` and follow it exactly.
> It is the canonical runtime contract; all other resources load on demand.

1. Load the Boot Manifest and canonical memory listed by its Boot Sequence.
2. Classify the task and, for non-trivial work, maintain `.agent/task-contracts/current.json`.
3. Run `python .agent/01-core/execution_gate.py` (or `python .agent/aos.py hydrate`) before implementation.
4. If READY, obey only the hydrated Mission Brief / broker-selected resources returned by the Execution Gate.
5. Before Done, run `python .agent/aos.py diff-check` and named verification through `.agent/01-core/evidence_recorder.py`; full verification is `governance_verify`.
6. Never fabricate evidence, bypass runtime hooks, or write outside the local project.
"""

    claude_md = f"""<!-- AOS-MANAGED-ADAPTER -->
Read the file `.agent/01-core/boot-manifest.md` and follow it exactly (AOS {label}).
It is your operating contract for this project.

Then read the memory files listed in the boot sequence and print the boot report.
Use `python .agent/aos.py hydrate` (or AOS MCP tools) for task-scoped rules and `python .agent/aos.py diff-check` before completion.
"""

    cursorrules = f"""# AOS-MANAGED-ADAPTER
Read the file `.agent/01-core/boot-manifest.md` and follow it exactly (AOS {label}).
It is your operating contract for this project.

Then read the memory files listed in the boot sequence and print the boot report.
"""

    cursor_mdc = f"""---
description: AOS {label} canonical operating contract and governance harness
alwaysApply: true
---
<!-- AOS-MANAGED-ADAPTER -->
# AOS {label} — Cursor Rule Adapter

Read `.agent/01-core/boot-manifest.md` and the canonical Boot Memory files first.
Do not preload INDEX, workflows, rules, profiles, or references unconditionally.
For medium/sensitive tasks, run `python .agent/aos.py gate --brief` before editing, `python .agent/aos.py diff-check` on changed files, and `python .agent/01-core/evidence_recorder.py --check <name>` before Done.
"""

    windsurfrules = f"""# AOS-MANAGED-ADAPTER
# Agent Operating System (AOS {label}) — Windsurf Entry Adapter

Read `.agent/01-core/boot-manifest.md` and follow it exactly.
Load only the Boot Manifest and the canonical memory files listed in its Boot Sequence.
Do not preload INDEX, operating-contract, workflows, rules, profiles, or heavy references.
For non-trivial tasks, run `python .agent/aos.py gate --brief` before implementation and `python .agent/aos.py diff-check` + `.agent/01-core/evidence_recorder.py` before Done.
"""

    windsurf_rule = f"""<!-- AOS-MANAGED-ADAPTER -->
# AOS {label} — Windsurf Workspace Rule

Follow `.agent/01-core/boot-manifest.md` as the single runtime authority.
Run `python .agent/aos.py hydrate` to load the task-scoped Mission Brief under the enforced context budget.
Verify changes with `python .agent/aos.py diff-check` and `.agent/01-core/evidence_recorder.py` before reporting Done.
"""

    copilot_md = f"""<!-- AOS-MANAGED-ADAPTER -->
Read the file `.agent/01-core/boot-manifest.md` and follow it exactly (AOS {label}).
It is your operating contract for this project.

Then read the memory files listed in the boot sequence and print the boot report.
"""

    claude_settings = json.dumps(
        {
            "_aos_managed": "AOS-MANAGED-ADAPTER",
            "_aos_version": version,
            "hooks": {
                "PreToolUse": [
                    {
                        "matcher": "Bash|Edit|Write|Read",
                        "hooks": [
                            {
                                "type": "command",
                                "command": "python .agent/hooks/pre_tool_guard.py",
                            }
                        ],
                    }
                ],
                "Stop": [
                    {
                        "hooks": [
                            {
                                "type": "command",
                                "command": "python .agent/hooks/stop_gate.py",
                            }
                        ]
                    }
                ],
            },
        },
        indent=2,
    ) + "\n"

    return {
        "AGENTS.md": agents_md,
        "CLAUDE.md": claude_md,
        ".cursorrules": cursorrules,
        ".cursor/rules/aos.mdc": cursor_mdc,
        ".windsurfrules": windsurfrules,
        ".windsurf/rules/aos.md": windsurf_rule,
        ".github/copilot-instructions.md": copilot_md,
        ".claude/settings.json": claude_settings,
    }


def check_adapters(root: Path = ROOT) -> dict:
    version = read_aos_version(root)
    expected = render_adapters(version)
    drifted: list[dict] = []
    synced: list[str] = []

    for rel, content in expected.items():
        target = root / rel
        if not target.exists():
            drifted.append({"path": rel, "reason": "missing"})
            continue
        actual = target.read_text(encoding="utf-8", errors="ignore")
        if actual.strip() != content.strip():
            drifted.append({"path": rel, "reason": "content_drift"})
        else:
            synced.append(rel)

    return {
        "status": "PASS" if not drifted else "DRIFT",
        "version": version,
        "synced": synced,
        "drifted": drifted,
    }


def sync_adapters(root: Path = ROOT) -> dict:
    version = read_aos_version(root)
    expected = render_adapters(version)
    written: list[str] = []
    for rel, content in expected.items():
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        written.append(rel)
    return {
        "status": "PASS",
        "version": version,
        "written": written,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync or check AOS tool adapters and hooks")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true")
    group.add_argument("--write", action="store_true")
    parser.add_argument("--root", default=str(ROOT))
    args = parser.parse_args()

    target_root = Path(args.root)
    if args.write:
        result = sync_adapters(target_root)
        print(json.dumps(result, indent=2))
        return 0
    result = check_adapters(target_root)
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
