"""AOS v9.0 Unified Command-Line Interface.

Single entrypoint replacing scattered script invocations:
  python .agent/aos.py start [--copy]            Print/copy canonical boot prompt
  python .agent/aos.py gate [--hydrate|--brief]  Run Execution Gate (+ Mission Brief)
  python .agent/aos.py hydrate [--max-lines N]   Print deduplicated Mission Brief
  python .agent/aos.py diff-check [--base REF]   Run Diff Gate against git changes
  python .agent/aos.py check <name>              Run named check & record evidence
  python .agent/aos.py archive                   Archive current evidence (SHA-256)
  python .agent/aos.py sync [--check]            Sync/verify all tool adapters & hooks
  python .agent/aos.py map [--write]             Auto-index codebase structure
  python .agent/aos.py doctor                    Diagnose drift & Init Fossilization
  python .agent/aos.py record-mistake ...        Record mistake + 3/3 auto-escalation
  python .agent/aos.py checkpoint ...            Create merge-safe session checkpoint
  python .agent/aos.py verify                    Run full governance + mutations + evals
  python .agent/aos.py mcp                       Start zero-dependency stdio MCP server
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

AGENT_DIR = Path(__file__).resolve().parent
CORE_DIR = AGENT_DIR / "01-core"
ROOT = AGENT_DIR.parent


def _load(name: str):
    import importlib.util

    path = CORE_DIR / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"aos_cli_{name}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="aos",
        description="AOS v9.0 — Agent Operating System Unified CLI",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_start = sub.add_parser("start", help="Print or copy canonical boot prompt")
    p_start.add_argument("--copy", action="store_true")
    p_start.add_argument("--print-only", action="store_true")

    p_gate = sub.add_parser("gate", help="Evaluate Execution Gate")
    p_gate.add_argument("--hydrate", action="store_true")
    p_gate.add_argument("--brief", action="store_true")

    p_hydrate = sub.add_parser("hydrate", help="Render budget-capped Mission Brief")
    p_hydrate.add_argument("--max-lines", type=int, default=None)
    p_hydrate.add_argument("--json", action="store_true")

    p_diff = sub.add_parser("diff-check", help="Run Diff Gate on modified files")
    p_diff.add_argument("--base", default=None)
    p_diff.add_argument("--scan-files", action="store_true")

    p_check = sub.add_parser("check", help="Run named Project Profile check with evidence")
    p_check.add_argument("check_name")
    p_check.add_argument("--timeout", type=int, default=300)

    sub.add_parser("archive", help="Archive current evidence bundle with SHA-256")

    p_sync = sub.add_parser("sync", help="Sync or verify all AI tool adapters and hooks")
    p_sync.add_argument("--check", action="store_true")

    p_map = sub.add_parser("map", help="Auto-index codebase structure")
    p_map.add_argument("--write", action="store_true")

    sub.add_parser("doctor", help="Diagnose drift, Init Fossilization, and wiring")

    p_mistake = sub.add_parser("record-mistake", help="Record learned mistake (auto-escalates at 3/3)")
    p_mistake.add_argument("--mistake", required=True)
    p_mistake.add_argument("--fix", required=True)
    p_mistake.add_argument("--type", dest="mistake_type", default="[Type B]")

    p_cp = sub.add_parser("checkpoint", help="Create merge-safe session handoff checkpoint")
    p_cp.add_argument("--summary", required=True)
    p_cp.add_argument("--next", dest="next_step", required=True)

    sub.add_parser("verify", help="Run full AOS governance, mutation, and eval suite")
    sub.add_parser("mcp", help="Start zero-dependency local stdio MCP server")

    args = parser.parse_args(argv)

    if args.command == "start":
        cmd = [sys.executable, str(AGENT_DIR / "start.py")]
        if args.copy:
            cmd.append("--copy")
        return subprocess.run(cmd, cwd=ROOT, check=False).returncode

    if args.command == "gate":
        gate = _load("execution_gate")
        try:
            res = gate.evaluate_current(hydrate=args.hydrate or args.brief)
        except Exception as exc:
            print(json.dumps({"status": "FAIL", "error": str(exc)}, indent=2))
            return 1
        if args.brief and res["status"] == "READY":
            print(res.get("brief_markdown", ""))
            return 0
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["status"] == "READY" else 2

    if args.command == "hydrate":
        loader = _load("core_loader")
        broker = _load("context_broker")
        task = broker.load_json(loader.resolve_task_contract_path(ROOT))
        project = broker.load_json(ROOT / ".agent/profiles/project.json")
        cmap = broker.load_json(CORE_DIR / "context-map.json")
        res = broker.hydrate_context(task, project, cmap, root=ROOT, max_lines=args.max_lines)
        if args.json:
            print(json.dumps({"status": "PASS", "context": res}, indent=2, ensure_ascii=False))
        else:
            print(res["brief_markdown"])
        return 0

    if args.command == "diff-check":
        loader = _load("core_loader")
        dg = _load("diff_gate")
        task_path = loader.resolve_task_contract_path(ROOT)
        task = json.loads(task_path.read_text(encoding="utf-8"))
        changed = dg.detect_git_changed_files(ROOT, args.base)
        res = dg.evaluate_diff(task, changed, root=ROOT, scan_files=args.scan_files)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["status"] == "PASS" else 2

    if args.command == "check":
        rec = _load("evidence_recorder")
        record = rec.run_named_check(args.check_name, timeout_seconds=args.timeout)
        print(json.dumps(record, indent=2, ensure_ascii=False))
        return 0 if record["status"] == "PASS" else 1

    if args.command == "archive":
        rec = _load("evidence_recorder")
        archived = rec.archive_bundle()
        print(json.dumps({"status": "PASS", "archive": str(archived)}, indent=2))
        return 0

    if args.command == "sync":
        sync = _load("adapter_sync")
        if args.check:
            res = sync.check_adapters(ROOT)
            print(json.dumps(res, indent=2))
            return 0 if res["status"] == "PASS" else 2
        res = sync.sync_adapters(ROOT)
        print(json.dumps(res, indent=2))
        return 0

    if args.command == "map":
        mapper = _load("codebase_mapper")
        scan = mapper.scan_codebase(ROOT)
        if args.write:
            out = ROOT / ".agent/04-memory/codebase-map.md"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(mapper.render_codebase_map_markdown(scan), encoding="utf-8")
            print(json.dumps({"status": "PASS", "written": str(out), "scan": scan}, indent=2))
        else:
            print(json.dumps({"status": "PASS", "scan": scan}, indent=2))
        return 0

    if args.command == "doctor":
        doc = _load("doctor")
        rep = doc.run_doctor(ROOT)
        print(json.dumps(rep, indent=2, ensure_ascii=False))
        return 0 if rep["status"] == "HEALTHY" else 1

    if args.command == "record-mistake":
        mm = _load("memory_manager")
        res = mm.record_mistake(
            mistake=args.mistake,
            fix=args.fix,
            mistake_type=args.mistake_type,
            root=ROOT,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if args.command == "checkpoint":
        mm = _load("memory_manager")
        res = mm.create_checkpoint(summary=args.summary, next_step=args.next_step, root=ROOT)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if args.command == "verify":
        return subprocess.run(
            [sys.executable, str(AGENT_DIR / "governance/verify.py")],
            cwd=ROOT,
            check=False,
        ).returncode

    if args.command == "mcp":
        mcp = _load("mcp_server")
        return mcp.serve_stdio()

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
