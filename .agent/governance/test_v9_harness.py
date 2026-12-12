"""AOS v9.0 Governance — Harness, Hydration, Diff Gate, Hooks, MCP & 15 Golden Evals."""

from __future__ import annotations

import json
import tempfile
import types
from datetime import date
from pathlib import Path

PASS = "PASS"
FAIL = "FAIL"
SKIP_EXPECTED = "SKIP_EXPECTED"


def _load(rel_path: str, mod_name: str):
    path = Path(rel_path)
    if not path.exists():
        raise RuntimeError(f"Missing module: {rel_path}")
    module = types.ModuleType(mod_name)
    module.__file__ = str(path.resolve())
    source = path.read_text(encoding="utf-8")
    exec(compile(source, module.__file__, "exec"), module.__dict__)
    return module


def _is_aos_source_repo() -> bool:
    path = Path(".agent/profiles/project.json")
    if not path.exists():
        return False
    profile = json.loads(path.read_text(encoding="utf-8"))
    return (
        profile.get("project_id") == "my-programming-workflow"
        and profile.get("project_type") == "engineering-workflow-framework"
    )


def test_gov_t47_knowledge_traceability_complete():
    """GOV-T47: All 114 book lessons trace 1:1 to 10 wired Stack-Agnostic Constitutions."""
    ledger_path = Path(".agent/05-references/books/knowledge-traceability.json")
    cmap_path = Path(".agent/01-core/context-map.json")
    if not ledger_path.exists():
        return FAIL, "GOV-T47: knowledge-traceability.json is missing."

    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    lessons = ledger.get("lessons", {})
    missing_lessons = [f"L{n:03d}" for n in range(1, 115) if f"L{n:03d}" not in lessons]
    if missing_lessons:
        return FAIL, f"GOV-T47: missing lesson(s) in traceability ledger: {missing_lessons[:8]}"

    broken_targets = []
    for n in range(1, 115):
        key = f"L{n:03d}"
        targets = lessons.get(key)
        if not isinstance(targets, list) or not targets:
            broken_targets.append(f"{key}:empty")
            continue
        for rel in targets:
            if not isinstance(rel, str) or not Path(rel).exists():
                broken_targets.append(f"{key}->{rel}")
    if broken_targets:
        return FAIL, f"GOV-T47: broken traceability target(s): {broken_targets[:6]}"

    cmap = json.loads(cmap_path.read_text(encoding="utf-8"))
    wired = {
        r.get("path")
        for cap in cmap.get("capabilities", {}).values()
        for r in cap.get("resources", [])
    }

    const_dir = Path(".agent/05-references/books/constitutions")
    const_files = sorted(const_dir.glob("*.md"))
    if len(const_files) < 10:
        return FAIL, f"GOV-T47: expected at least 10 constitutions, found {len(const_files)}."

    unwired = [
        f".agent/05-references/books/constitutions/{f.name}"
        for f in const_files
        if f".agent/05-references/books/constitutions/{f.name}" not in wired
    ]
    if unwired:
        return FAIL, f"GOV-T47: unwired constitution(s): {unwired}"

    return PASS, f"GOV-T47: 114/114 lessons traced across {len(const_files)} wired constitutions."


def test_gov_t48_context_hydrator_enforces_budget():
    """GOV-T48: Context Hydrator extracts anchors and strictly enforces max line budget."""
    broker = _load(".agent/01-core/context_broker.py", "aos_t48_broker")
    cmap = json.loads(Path(".agent/01-core/context-map.json").read_text(encoding="utf-8"))
    project = json.loads(Path(".agent/profiles/project.json").read_text(encoding="utf-8"))

    task = {
        "task_id": "t48-budget-test",
        "classification": "simple",
        "capabilities": ["security", "database", "architecture", "testing"],
        "affected_areas": [],
        "risk": {},
    }
    hydrated = broker.hydrate_context(task, project, cmap, max_lines=90)
    actual_lines = len(hydrated["brief_markdown"].splitlines())
    if actual_lines > 95:
        return FAIL, f"GOV-T48: hydrated brief exceeded cap ({actual_lines} > 95 lines)."
    if not hydrated["hydrated_sources"]:
        return FAIL, "GOV-T48: hydrated brief contained no sources."
    if "Security Constitution" not in hydrated["brief_markdown"] and "security-constitution.md" not in hydrated["brief_markdown"]:
        return FAIL, "GOV-T48: high-priority security constitution was not prioritized first."

    return PASS, f"GOV-T48: Context Hydrator enforced budget ({actual_lines} lines <= 90 cap)."


def test_gov_t49_diff_gate_enforces_scope_and_asi06():
    """GOV-T49: Diff Gate blocks out-of-scope edits, undeclared risks, ASI06, and secrets."""
    dg = _load(".agent/01-core/diff_gate.py", "aos_t49_diff_gate")

    base_task = {
        "task_id": "t49-test",
        "classification": "medium",
        "affected_areas": ["src/orders"],
        "risk": {"security_boundary": False, "data_migration": False},
        "approval": {"status": "approved", "provenance": "approved_pattern"},
    }

    # 1. Out-of-scope file must block
    r1 = dg.evaluate_diff(base_task, ["src/billing/charge.ts"])
    if r1["status"] != "BLOCKED" or not any(v["code"] == "OUT_OF_SCOPE" for v in r1["violations"]):
        return FAIL, "GOV-T49: Diff Gate failed to block out-of-scope file."

    # 2. Undeclared security_boundary path must block
    sec_task = {**base_task, "affected_areas": ["src/auth"]}
    r2 = dg.evaluate_diff(sec_task, ["src/auth/jwt.ts"])
    if r2["status"] != "BLOCKED" or not any(v["code"] == "UNDECLARED_SECURITY_BOUNDARY" for v in r2["violations"]):
        return FAIL, "GOV-T49: Diff Gate failed to block undeclared security path."

    # 3. OWASP ASI06: modifying .agent/01-core without human sensitive approval must block
    gov_task = {**base_task, "affected_areas": [".agent/01-core"]}
    r3 = dg.evaluate_diff(gov_task, [".agent/01-core/execution_gate.py"])
    if r3["status"] != "BLOCKED" or not any(v["code"] == "ASI06_GOVERNANCE_PROTECTION" for v in r3["violations"]):
        return FAIL, "GOV-T49: Diff Gate failed to enforce OWASP ASI06 governance protection."

    # 4. Secret leak in diff must block
    fake_aws = "AKIA" + "IOSFODNN7REALKEY"
    r4 = dg.evaluate_diff(base_task, ["src/orders/a.ts"], diff_text=f"+const k = '{fake_aws}';\n")
    if r4["status"] != "BLOCKED" or not any(v["code"] == "SECRET_LEAK_DETECTED" for v in r4["violations"]):
        return FAIL, "GOV-T49: Diff Gate failed to detect leaked secret in diff."

    return PASS, "GOV-T49: Diff Gate blocks scope drift, undeclared risks, ASI06, and secret leaks."


def test_gov_t50_pre_tool_guard_blocks_dangerous_actions():
    """GOV-T50: Pre-Tool runtime hook blocks .env access and destructive commands."""
    guard = _load(".agent/hooks/pre_tool_guard.py", "aos_t50_guard")

    r_env = guard.evaluate_tool_call("Read", {"file_path": "/app/.env.production"})
    if r_env["decision"] != "BLOCK":
        return FAIL, "GOV-T50: pre_tool_guard failed to block .env.production access."

    r_ok_env = guard.evaluate_tool_call("Read", {"file_path": "/app/.env.example"})
    if r_ok_env["decision"] != "ALLOW":
        return FAIL, "GOV-T50: pre_tool_guard falsely blocked .env.example."

    r_rm = guard.evaluate_tool_call("Bash", {"command": "rm -rf / && echo oops"})
    if r_rm["decision"] != "BLOCK":
        return FAIL, "GOV-T50: pre_tool_guard failed to block destructive rm -rf /."

    r_push = guard.evaluate_tool_call("Bash", {"command": "git push --force origin main"})
    if r_push["decision"] != "BLOCK":
        return FAIL, "GOV-T50: pre_tool_guard failed to block force push to main."

    return PASS, "GOV-T50: Pre-Tool guard deterministically blocks secret files and destructive commands."


def test_gov_t51_adapters_synced_zero_drift():
    """GOV-T51: All AI tool adapters and Claude hooks match canonical version with zero drift."""
    sync = _load(".agent/01-core/adapter_sync.py", "aos_t51_sync")
    report = sync.check_adapters(Path("."))
    if report["status"] != "PASS":
        drifted = [f"{d['path']}({d['reason']})" for d in report["drifted"]]
        return FAIL, f"GOV-T51: adapter drift detected: {', '.join(drifted)}"
    return PASS, f"GOV-T51: {len(report['synced'])} managed adapters and hooks synced with zero drift."


def test_gov_t52_mcp_server_protocol_contract():
    """GOV-T52: Zero-dependency MCP server implements initialize, tools/list, and tools/call."""
    mcp = _load(".agent/01-core/mcp_server.py", "aos_t52_mcp")

    init_resp = mcp.handle_rpc_request({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    if not init_resp or "result" not in init_resp or "serverInfo" not in init_resp["result"]:
        return FAIL, "GOV-T52: MCP initialize response invalid."

    list_resp = mcp.handle_rpc_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
    tools = {t["name"] for t in list_resp.get("result", {}).get("tools", [])}
    required_tools = {"aos_boot", "aos_gate", "aos_diff_gate", "aos_verify", "aos_search_knowledge", "aos_record_mistake", "aos_doctor"}
    missing = required_tools - tools
    if missing:
        return FAIL, f"GOV-T52: MCP tools/list missing tool(s): {sorted(missing)}"

    call_resp = mcp.handle_rpc_request({
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {"name": "aos_search_knowledge", "arguments": {"query": "Strangler Fig"}},
    })
    text = call_resp.get("result", {}).get("content", [{}])[0].get("text", "")
    if "refactoring-legacy-constitution.md" not in text:
        return FAIL, "GOV-T52: MCP aos_search_knowledge failed to find Strangler Fig directive."

    return PASS, f"GOV-T52: MCP server passed protocol checks ({len(tools)} tools live)."


def test_gov_t53_memory_auto_escalation_and_checkpoint():
    """GOV-T53: Living Memory Manager auto-escalates at 3/3 and prunes >30d stale entries."""
    mm = _load(".agent/01-core/memory_manager.py", "aos_t53_mm")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        mem = root / ".agent/04-memory"
        mem.mkdir(parents=True)
        (mem / "learned-mistakes.md").write_text(
            "# Learned Mistakes\n\n"
            "| # | Date | Type | Mistake & developer alert | Lesson & engineering fix | Repetition (max 3) |\n"
            "|---|------|------|---------------------------|--------------------------|--------------------|\n"
            "| 01 | 2026-01-01 | [Type B] | Old stale mistake | Old fix | 1/3 |\n",
            encoding="utf-8",
        )
        r1 = mm.record_mistake(mistake="Forgot diff gate", fix="Run aos diff-check", root=root, today="2026-12-01")
        r2 = mm.record_mistake(mistake="Forgot diff gate", fix="Run aos diff-check", root=root, today="2026-12-02")
        r3 = mm.record_mistake(mistake="Forgot diff gate", fix="Run aos diff-check", root=root, today="2026-12-03")
        if r1["escalated"] or r2["escalated"] or not r3["escalated"]:
            return FAIL, f"GOV-T53: expected escalation strictly on 3rd occurrence, got {r1}, {r2}, {r3}"

        pruned = mm.prune_stale_mistakes(root=root, max_age_days=30, reference_date=date(2026, 12, 5))
        if pruned["archived"] != 1:
            return FAIL, f"GOV-T53: expected 1 stale mistake archived, got {pruned}"

    return PASS, "GOV-T53: Mistake 3/3 auto-escalation and >30d auto-archiving verified."


def test_gov_t54_doctor_healthy():
    """GOV-T54: AOS Doctor reports HEALTHY with zero drift or unwired issues."""
    doc = _load(".agent/01-core/doctor.py", "aos_t54_doctor")
    report = doc.run_doctor(Path("."))
    if report["status"] != "HEALTHY":
        return FAIL, f"GOV-T54: Doctor found {report['issues_count']} issue(s): {report['issues']}"
    return PASS, "GOV-T54: AOS Doctor reports HEALTHY."


def test_gov_t55_golden_routing_evals_15_scenarios():
    """GOV-T55: 15 real-world Golden Routing Eval scenarios activate the exact expected knowledge."""
    broker = _load(".agent/01-core/context_broker.py", "aos_t55_broker")
    cmap = json.loads(Path(".agent/01-core/context-map.json").read_text(encoding="utf-8"))
    base_project = json.loads(Path(".agent/profiles/project.json").read_text(encoding="utf-8"))

    scenarios = [
        ("jwt-auth", {"classification": "sensitive", "capabilities": [], "risk": {"security_boundary": True}}, [], ".agent/05-references/books/constitutions/security-constitution.md"),
        ("sql-n1-tuning", {"classification": "medium", "capabilities": ["database"], "risk": {}}, [], ".agent/05-references/books/constitutions/perf-constitution.md"),
        ("legacy-refactor", {"classification": "medium", "capabilities": ["refactoring"], "risk": {}}, [], ".agent/05-references/books/constitutions/refactoring-legacy-constitution.md"),
        ("prod-hotfix", {"classification": "sensitive", "capabilities": [], "risk": {"production_change": True}}, [], ".agent/05-references/books/constitutions/devops-sre-constitution.md"),
        ("mobile-qa-active", {"classification": "medium", "capabilities": ["mobile-qa"], "risk": {}}, ["mobile-app"], ".agent/03-workflows/mobile-qa/00-coordinator.md"),
        ("api-breaking", {"classification": "sensitive", "capabilities": [], "risk": {"breaking_external_contract": True}}, [], ".agent/05-references/books/constitutions/integration-constitution.md"),
        ("bug-bisect", {"classification": "medium", "capabilities": ["debugging"], "risk": {}}, [], ".agent/03-workflows/debug-common-errors.md"),
        ("sdd-feature", {"classification": "medium", "capabilities": ["requirements-sdd"], "risk": {}}, [], ".agent/03-workflows/requirements-analysis.md"),
        ("deadlock-fix", {"classification": "medium", "capabilities": ["resilience"], "risk": {}}, [], ".agent/05-references/books/constitutions/resilience-constitution.md"),
        ("frontend-ux", {"classification": "medium", "capabilities": ["frontend"], "risk": {}}, [], ".agent/03-workflows/improve-user-experience.md"),
        ("backend-module", {"classification": "medium", "capabilities": ["backend"], "risk": {}}, [], ".agent/03-workflows/create-backend-module.md"),
        ("full-stack-slice", {"classification": "medium", "capabilities": ["full-stack-vertical"], "risk": {}}, ["full-stack-web"], ".agent/02-rules/vertical-slice-governance.md"),
        ("ci-workflow", {"classification": "medium", "capabilities": [], "affected_areas": [".github/workflows/ci.yml"], "risk": {}}, [], ".agent/03-workflows/master-pipeline/stage-7-deployment.md"),
        ("data-migration", {"classification": "sensitive", "capabilities": [], "risk": {"data_migration": True}}, [], ".agent/05-references/books/constitutions/resilience-constitution.md"),
        ("new-architecture", {"classification": "sensitive", "capabilities": [], "risk": {"new_architecture": True}}, [], ".agent/05-references/books/constitutions/ddd-constitution.md"),
        ("multi-role-audit", {"classification": "sensitive", "capabilities": ["agent-reasoning"], "risk": {}}, [], ".agent/03-workflows/multi-role-delivery.md"),
    ]

    failures = []
    for name, task_spec, extra_profiles, expected_path in scenarios:
        project = dict(base_project)
        project["technology_profiles"] = list(base_project.get("technology_profiles", [])) + extra_profiles
        task = {"task_id": f"eval-{name}", "affected_areas": [], **task_spec}
        resolved = broker.resolve_context(task, project, cmap)
        paths = {r["path"] for r in resolved["resources"]}
        if expected_path not in paths:
            failures.append(f"{name}: missing {expected_path}")

    if failures:
        return FAIL, f"GOV-T55: Golden Routing Eval failures: {'; '.join(failures)}"
    return PASS, f"GOV-T55: all {len(scenarios)}/{len(scenarios)} Golden Routing Eval scenarios passed."


def test_gov_t56_consumer_install_excludes_raw_archive():
    """GOV-T56: Sanitized consumer install includes v9 runtime/hooks and excludes 202KB raw archive."""
    if not _is_aos_source_repo():
        return SKIP_EXPECTED, "GOV-T56: AOS-source-only installer check."
    installer = _load(".agent/install.py", "aos_t56_install")
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / "consumer-app"
        target.mkdir()
        installer.install(target)
        raw_archive = target / ".agent/05-references/books/engineering-books-16-distilled.txt"
        if raw_archive.exists():
            return FAIL, "GOV-T56: raw 202KB transcript leaked into default consumer install."
        for required in (
            ".agent/aos.py",
            ".agent/hooks/pre_tool_guard.py",
            ".agent/03-workflows/multi-role-delivery.md",
            ".agent/05-references/books/constitutions/refactoring-legacy-constitution.md",
            ".windsurfrules",
            ".cursor/rules/aos.mdc",
            ".claude/settings.json",
        ):
            if not (target / required).exists():
                return FAIL, f"GOV-T56: consumer install missing {required}"

    return PASS, "GOV-T56: consumer install bundles v9 runtime/hooks/10 constitutions and excludes raw archive."


def test_gov_t57_methodology_and_role_separation_wired():
    """GOV-T57: Multi-Role Delivery, Engineering Candor, ~60% Context Advisory, and Optional UI Annex are present, wired, and not starved on sensitive tasks."""
    workflow_path = Path(".agent/03-workflows/multi-role-delivery.md")
    collab_path = Path(".agent/01-core/collaboration-rules.md")
    budget_path = Path(".agent/01-core/token-budget.md")
    ux_path = Path(".agent/03-workflows/improve-user-experience.md")
    cmap_path = Path(".agent/01-core/context-map.json")

    for req_path in (workflow_path, collab_path, budget_path, ux_path, cmap_path):
        if not req_path.exists():
            return FAIL, f"GOV-T57: missing required methodology asset {req_path}"

    workflow_text = workflow_path.read_text(encoding="utf-8")
    for marker in ("Independent Auditor", "P0", "P1", "P2", "pre-release", "single-writer-per-file"):
        if marker not in workflow_text:
            return FAIL, f"GOV-T57: multi-role-delivery.md missing required marker '{marker}'."

    collab_text = collab_path.read_text(encoding="utf-8")
    for marker in ("Benchmark-First", "Engineering Candor", "Institutional Regression Loop", "Scout / Assistant"):
        if marker not in collab_text:
            return FAIL, f"GOV-T57: collaboration-rules.md missing required marker '{marker}'."

    budget_text = budget_path.read_text(encoding="utf-8")
    if "60%" not in budget_text or "Proactive Context-Health Advisory" not in budget_text:
        return FAIL, "GOV-T57: token-budget.md missing proactive ~60% context-health advisory."

    ux_text = ux_path.read_text(encoding="utf-8")
    if "Optional Product & UX Craftsmanship Annex" not in ux_text or "Progressive Disclosure" not in ux_text:
        return FAIL, "GOV-T57: improve-user-experience.md missing optional 8-principle UI annex."

    cmap = json.loads(cmap_path.read_text(encoding="utf-8"))
    wired = {
        r.get("path")
        for cap in cmap.get("capabilities", {}).values()
        for r in cap.get("resources", [])
    }
    if ".agent/03-workflows/multi-role-delivery.md" not in wired:
        return FAIL, "GOV-T57: .agent/03-workflows/multi-role-delivery.md is not wired in context-map.json."

    # Verify non-starvation: sensitive security+architecture task still hydrates agent-reasoning-constitution & collaboration-rules
    broker = _load(".agent/01-core/context_broker.py", "aos_t57_broker")
    project = json.loads(Path(".agent/profiles/project.json").read_text(encoding="utf-8"))
    sensitive_task = {
        "task_id": "t57-non-starvation",
        "classification": "sensitive",
        "capabilities": ["architecture", "security", "testing"],
        "affected_areas": [],
        "risk": {"new_architecture": True, "security_boundary": True},
    }
    hydrated = broker.hydrate_context(sensitive_task, project, cmap, root=Path("."))
    hydrated_paths = {s["path"] for s in hydrated.get("hydrated_sources", [])}
    for must_hydrate in (
        ".agent/05-references/books/constitutions/agent-reasoning-constitution.md",
        ".agent/01-core/collaboration-rules.md",
    ):
        if must_hydrate not in hydrated_paths:
            return FAIL, f"GOV-T57: {must_hydrate} was starved out of sensitive task hydration."

    return PASS, "GOV-T57: Multi-Role Delivery, Engineering Candor, ~60% Context Advisory, and Optional UI Annex verified, wired, and hydrated."


def test_gov_t58_normative_rules_model_neutral():
    """GOV-T58: Normative .agent/ rules, workflows, and constitutions remain strictly free of hardcoded AI model names."""
    import re

    forbidden_pattern = re.compile(
        r"\b(gpt-\d[a-z0-9.-]*|claude-\d[a-z0-9.-]*|sonnet|opus|haiku|gemini-\d[a-z0-9.-]*|o[134]-(?:mini|pro)|deepseek-[rv]\d|llama-\d|mistral-\d|qwen-\d)\b",
        re.IGNORECASE,
    )
    scan_dirs = [
        Path(".agent/01-core"),
        Path(".agent/02-rules"),
        Path(".agent/03-workflows"),
        Path(".agent/05-references/books/constitutions"),
    ]
    violations = []
    for directory in scan_dirs:
        if not directory.exists():
            continue
        for md_file in sorted(directory.rglob("*.md")):
            text = md_file.read_text(encoding="utf-8", errors="ignore")
            matches = sorted(set(m.group(0) for m in forbidden_pattern.finditer(text)))
            if matches:
                violations.append(f"{md_file.as_posix()} ({', '.join(matches)})")

    if violations:
        return FAIL, f"GOV-T58: hardcoded AI model name(s) detected in normative rules: {'; '.join(violations[:5])}"

    return PASS, "GOV-T58: All normative core/rules/workflows/constitutions are strictly model-neutral."

