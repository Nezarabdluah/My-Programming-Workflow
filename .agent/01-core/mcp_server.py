"""AOS v9.0 Zero-Dependency Local MCP Server (stdio JSON-RPC 2.0).

Exposes AOS runtime engines directly as native Model Context Protocol tools
for Claude Code, Cursor, Windsurf, Codex, and Gemini CLI — using only the
Python standard library (zero external dependencies).

Tools exposed:
  - aos_boot: return canonical boot prompt & version
  - aos_gate: evaluate Execution Gate (+ optional hydrated Mission Brief)
  - aos_diff_gate: evaluate git diff vs task scope, risks, ASI06, and secrets
  - aos_verify: run a named Project Profile verification check & record evidence
  - aos_search_knowledge: search the 10 constitutions, REF catalog, and 114-lesson map
  - aos_record_mistake: log/increment a learned mistake with 3/3 auto-escalation
  - aos_doctor: diagnose drift, Init Fossilization, and wiring gaps
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

CORE_DIR = Path(__file__).resolve().parent
AGENT_DIR = CORE_DIR.parent
ROOT = Path(".")

PROTOCOL_VERSION = "2024-11-05"
SERVER_INFO = {"name": "aos-governance-mcp", "version": "9.0.0"}


def _load(name: str):
    import importlib.util

    path = CORE_DIR / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"aos_mcp_{name}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


TOOL_DEFINITIONS = [
    {
        "name": "aos_boot",
        "description": "Load the canonical AOS boot prompt (Boot Manifest + durable memory under 150 lines).",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "aos_gate",
        "description": "Evaluate AOS Execution Gate and optionally hydrate a token-budgeted Mission Brief for the active task.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "hydrate": {"type": "boolean", "default": True},
            },
        },
    },
    {
        "name": "aos_diff_gate",
        "description": "Audit current Git changes against task affected_areas, sensitive paths, OWASP ASI06, A03 dependencies, and secret leaks.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "base_ref": {"type": "string"},
            },
        },
    },
    {
        "name": "aos_verify",
        "description": "Execute a named Project Profile verification check via Evidence Recorder and capture SHA-256 evidence.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "check_name": {"type": "string"},
                "timeout_seconds": {"type": "integer", "default": 300},
            },
            "required": ["check_name"],
        },
    },
    {
        "name": "aos_search_knowledge",
        "description": "Search across the 10 Stack-Agnostic Constitutions, REF catalog, and 114-lesson traceability ledger.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "max_hits": {"type": "integer", "default": 8},
            },
            "required": ["query"],
        },
    },
    {
        "name": "aos_record_mistake",
        "description": "Record or increment a learned mistake in learned-mistakes.md with automatic 3/3 escalation flagging.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "mistake": {"type": "string"},
                "fix": {"type": "string"},
                "mistake_type": {"type": "string", "default": "[Type B]"},
            },
            "required": ["mistake", "fix"],
        },
    },
    {
        "name": "aos_doctor",
        "description": "Run AOS Doctor diagnostics to detect Init Fossilization, adapter drift, and unwired constitutions.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


def search_knowledge(query: str, *, max_hits: int = 8, root: Path = ROOT) -> dict:
    needle = query.strip().lower()
    if not needle:
        return {"query": query, "hits": []}
    search_paths = list((root / ".agent/05-references/books/constitutions").glob("*.md"))
    for extra in (
        root / ".agent/05-references/engineering-rules-catalog-REF.md",
        root / ".agent/01-core/collaboration-rules.md",
        root / ".agent/03-workflows/multi-role-delivery.md",
    ):
        if extra.exists():
            search_paths.append(extra)

    hits: list[dict] = []
    for path in sorted(search_paths):
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
        for idx, line in enumerate(lines, 1):
            if needle in line.lower():
                start = max(0, idx - 2)
                end = min(len(lines), idx + 3)
                hits.append({
                    "path": path.relative_to(root).as_posix(),
                    "line": idx,
                    "excerpt": "\n".join(lines[start:end]),
                })
                if len(hits) >= max_hits:
                    return {"query": query, "hits": hits}
    return {"query": query, "hits": hits}


def dispatch_tool(name: str, arguments: dict | None = None, *, root: Path = ROOT) -> dict:
    args = arguments if isinstance(arguments, dict) else {}

    if name == "aos_boot":
        import importlib.util

        start_path = root / ".agent/start.py"
        spec = importlib.util.spec_from_file_location("aos_mcp_start", start_path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return {"status": "PASS", "boot_prompt": mod.build_boot_prompt(root)}

    if name == "aos_gate":
        gate = _load("execution_gate")
        hydrate = bool(args.get("hydrate", True))
        return gate.evaluate_current(hydrate=hydrate)

    if name == "aos_diff_gate":
        loader = _load("core_loader")
        dg = _load("diff_gate")
        task_path = loader.resolve_task_contract_path(root)
        task = json.loads(task_path.read_text(encoding="utf-8"))
        changed = dg.detect_git_changed_files(root, args.get("base_ref"))
        return dg.evaluate_diff(task, changed, root=root, scan_files=True)

    if name == "aos_verify":
        rec = _load("evidence_recorder")
        check_name = str(args.get("check_name", "")).strip()
        raw_timeout = int(args.get("timeout_seconds", 300))
        timeout = max(1, min(600, raw_timeout))
        return rec.run_named_check(check_name, timeout_seconds=timeout)

    if name == "aos_search_knowledge":
        raw_hits = int(args.get("max_hits", 8))
        max_hits = max(1, min(50, raw_hits))
        return search_knowledge(
            str(args.get("query", "")),
            max_hits=max_hits,
            root=root,
        )

    if name == "aos_record_mistake":
        mm = _load("memory_manager")
        return mm.record_mistake(
            mistake=str(args.get("mistake", "")),
            fix=str(args.get("fix", "")),
            mistake_type=str(args.get("mistake_type", "[Type B]")),
            root=root,
        )

    if name == "aos_doctor":
        doc = _load("doctor")
        return doc.run_doctor(root=root)

    raise ValueError(f"Unknown MCP tool: {name}")


def handle_rpc_request(request: dict, *, root: Path = ROOT) -> dict | None:
    req_id = request.get("id")
    method = request.get("method", "")
    params = request.get("params", {}) or {}

    if method == "notifications/initialized":
        return None

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": SERVER_INFO,
            },
        }

    if method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"tools": TOOL_DEFINITIONS},
        }

    if method == "tools/call":
        tool_name = params.get("name", "")
        tool_args = params.get("arguments", {})
        try:
            payload = dispatch_tool(tool_name, tool_args, root=root)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [
                        {
                            "type": "text",
                            "text": json.dumps(payload, indent=2, ensure_ascii=False),
                        }
                    ]
                },
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "isError": True,
                    "content": [{"type": "text", "text": f"AOS MCP Error: {exc}"}],
                },
            }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def serve_stdio() -> int:
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
        except json.JSONDecodeError as exc:
            err = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": f"Parse error: {exc}"},
            }
            sys.stdout.write(json.dumps(err) + "\n")
            sys.stdout.flush()
            continue
        response = handle_rpc_request(request)
        if response is not None:
            sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(serve_stdio())
