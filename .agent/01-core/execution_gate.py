"""AOS v9.0 Execution Gate.

Single executable pre-implementation checkpoint combining:
1. Task Contract validation
2. Approval Engine evaluation
3. Context Broker resolution (+ optional budget-enforced Context Hydration)
4. Verification command resolution against the Project Profile
"""

from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

CORE_DIR = Path(__file__).resolve().parent
TASK_PATH = Path(".agent/task-contracts/current.json")
PROJECT_PATH = Path(".agent/profiles/project.json")
POLICY_PATH = CORE_DIR / "approval-policy.json"
REGISTRY_PATH = CORE_DIR / "approval-registry.json"
MAP_PATH = CORE_DIR / "context-map.json"


class ExecutionGateError(ValueError):
    pass


def _module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _json(path: Path) -> dict:
    if not path.exists():
        raise ExecutionGateError(f"Missing required file: {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ExecutionGateError(f"Invalid JSON in {path}: {exc}") from exc


def evaluate_execution(
    task: dict,
    project: dict,
    policy: dict,
    registry: dict,
    context_map: dict,
    *,
    hydrate: bool = False,
    root: Path = Path("."),
) -> dict:
    task_contract = _module("aos_task_contract_gate", CORE_DIR / "task_contract.py")
    approval_engine = _module("aos_approval_gate", CORE_DIR / "approval_engine.py")
    context_broker = _module("aos_context_gate", CORE_DIR / "context_broker.py")

    try:
        task_contract.validate_task_contract(task)
        approval = approval_engine.evaluate_approval(task, policy, registry)
    except Exception as exc:
        raise ExecutionGateError(str(exc)) from exc

    if approval.get("decision") != "APPROVED":
        return {
            "status": "BLOCKED",
            "execution_mode": "HUMAN_REQUIRED",
            "task_id": task.get("task_id"),
            "approval": approval,
            "resources": [],
            "verification": [],
        }

    try:
        if hydrate:
            context = context_broker.hydrate_context(task, project, context_map, root=root)
        else:
            context = context_broker.resolve_context(task, project, context_map)
    except Exception as exc:
        raise ExecutionGateError(str(exc)) from exc

    project_commands = project.get("commands", {})
    requested_checks = task.get("verification", [])
    unknown_checks = [
        name for name in requested_checks
        if name not in project_commands
    ]
    if unknown_checks:
        raise ExecutionGateError(
            "Task Contract requests unknown verification check(s): "
            + ", ".join(sorted(unknown_checks))
        )

    output = {
        "status": "READY",
        "execution_mode": approval.get("execution_mode"),
        "task_id": task.get("task_id"),
        "approval": approval,
        "budget_lines": context.get("budget_lines"),
        "effective_capabilities": context.get("effective_capabilities", []),
        "resources": context.get("resources", []),
        "skipped_resources": context.get("skipped", []),
        "verification": requested_checks,
    }
    if hydrate:
        output["total_lines"] = context.get("total_lines")
        output["truncated"] = context.get("truncated", [])
        output["brief_markdown"] = context.get("brief_markdown", "")
    return output


def evaluate_current(*, hydrate: bool = False) -> dict:
    loader = _module("aos_core_loader_gate", CORE_DIR / "core_loader.py")
    task_path = loader.resolve_task_contract_path(Path("."))
    return evaluate_execution(
        _json(task_path),
        _json(PROJECT_PATH),
        _json(POLICY_PATH),
        _json(REGISTRY_PATH),
        _json(MAP_PATH),
        hydrate=hydrate,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate AOS Execution Gate")
    parser.add_argument("--hydrate", action="store_true", help="Include hydrated Mission Brief in JSON")
    parser.add_argument("--brief", action="store_true", help="Print hydrated Markdown Mission Brief when READY")
    args = parser.parse_args()

    try:
        result = evaluate_current(hydrate=args.hydrate or args.brief)
    except ExecutionGateError as exc:
        print(json.dumps({"status": "FAIL", "error": str(exc)}, indent=2))
        return 1

    if args.brief and result["status"] == "READY":
        print(result.get("brief_markdown", ""))
        return 0

    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["status"] == "READY" else 2


if __name__ == "__main__":
    raise SystemExit(main())
