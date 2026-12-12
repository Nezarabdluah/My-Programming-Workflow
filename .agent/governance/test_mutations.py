"""AOS Governance — Mutation Tests (v9.0.0)

Proves that governance checks actually FAIL when violations are introduced.
A check that never fails is a rubber-stamp — mutation tests prevent that.

Usage:
  python test_mutations.py
"""
import json
import sys
import shutil
import tempfile
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# Add governance dir to path
gov_dir = str(Path(__file__).parent)
if gov_dir not in sys.path:
    sys.path.insert(0, gov_dir)


def _backup_and_write(path, content):
    """Backup original file and write mutation content."""
    backup = path.with_suffix(path.suffix + ".mutation_backup")
    if path.exists():
        shutil.copy2(path, backup)
    path.write_text(content, encoding="utf-8")
    return backup


def _restore(path, backup):
    """Restore original file from backup."""
    if backup.exists():
        shutil.copy2(backup, path)
        backup.unlink()
    elif path.exists():
        path.unlink()


def run_mutation(name, setup_fn, check_fn, expect_fail=True):
    """Run a single mutation test."""
    backups = []
    try:
        backups = setup_fn()
        result = check_fn()

        if isinstance(result, tuple):
            status = result[0]
            msg = result[1]
        else:
            status = "ERROR"
            msg = f"Bad return: {result}"

        if expect_fail:
            # We expect the check to FAIL
            if status == "FAIL":
                print(f"  ✅ MUTATION {name}: Check correctly detected the violation.")
                return True
            else:
                print(f"  ❌ MUTATION {name}: Check DID NOT detect violation! Got: [{status}] {msg}")
                return False
        else:
            if status == "PASS":
                print(f"  ✅ MUTATION {name}: Check correctly passed after fix.")
                return True
            else:
                print(f"  ❌ MUTATION {name}: Expected PASS but got: [{status}] {msg}")
                return False
    except Exception as e:
        print(f"  💥 MUTATION {name}: Crashed: {e}")
        return False
    finally:
        for path, backup in backups:
            _restore(path, backup)


def mut_t04_exceed_mistakes_cap():
    """Mutate learned-mistakes.md to have 25 mistakes (exceeds cap of 20)."""
    from test_memory import test_gov_t04_mistakes_cap
    path = Path(".agent/04-memory/learned-mistakes.md")

    def setup():
        rows = "\n".join(
            f"| {i:02d} | 2026-01-01 | [Type B] | Test mistake {i} | Fix {i} | 1/3 |"
            for i in range(1, 26)
        )
        content = f"# Learned Mistakes\n\n| # | Date | Type | Mistake | Fix | Rep |\n|---|------|------|---------|-----|-----|\n{rows}\n"
        backup = _backup_and_write(path, content)
        return [(path, backup)]

    return run_mutation("T04-EXCEED-CAP", setup, test_gov_t04_mistakes_cap)


def mut_t05_missing_memory_file():
    """Mutate by temporarily renaming a required memory file."""
    from test_memory import test_gov_t05_handoff_validity
    path = Path(".agent/04-memory/decisions.md")
    hidden = path.with_suffix(".md.mutation_hidden")

    def setup():
        if path.exists():
            shutil.move(str(path), str(hidden))
        return [(path, hidden)]

    return run_mutation("T05-MISSING-FILE", setup, test_gov_t05_handoff_validity)


def mut_t09_done_without_state_history():
    """Mutate: completed sensitive task without ordered state history."""
    from test_state import test_gov_t09_workflow_integrity
    path = Path(".agent/04-memory/active-tasks.md")

    def setup():
        content = """# Active Tasks

## T999 — Mutation Test 🔴
- **State:** **Done**
- Acceptance criteria: mutation-only test
- [x] Implementation complete
"""
        backup = _backup_and_write(path, content)
        return [(path, backup)]

    return run_mutation(
        "T09-DONE-WITHOUT-HISTORY",
        setup,
        test_gov_t09_workflow_integrity,
    )



def mut_t10_missing_referenced_adr():
    """Mutate all ADR sources so runtime policy ADR references disappear."""
    from test_rules import test_gov_t10_decision_consistency
    paths = [
        Path(".agent/adr/system-decisions.md"),
        Path(".agent/04-memory/decisions.md"),
    ]

    def setup():
        content = """# Decisions

## ADR-099: Complete but unrelated
**Status**: Approved
**Context**: Mutation test context.
**Decision**: Keep only ADR-099.
**Consequences**: Runtime references must now fail.
"""
        backups = []
        for path in paths:
            if path.exists():
                backups.append((path, _backup_and_write(path, content)))
        return backups

    return run_mutation(
        "T10-MISSING-REFERENCED-ADR",
        setup,
        test_gov_t10_decision_consistency,
    )


def mut_t10_incomplete_adr():
    """Mutate every ADR-006 source into the same incomplete decision."""
    from test_rules import test_gov_t10_decision_consistency
    paths = [
        Path(".agent/adr/system-decisions.md"),
        Path(".agent/04-memory/decisions.md"),
    ]

    def setup():
        content = """# Decisions

## ADR-006: Incomplete mutation
**Status**: Approved
**Context**: This intentionally lacks Decision and Consequences.
"""
        backups = []
        for path in paths:
            if path.exists():
                backups.append((path, _backup_and_write(path, content)))
        return backups

    return run_mutation(
        "T10-INCOMPLETE-ADR",
        setup,
        test_gov_t10_decision_consistency,
    )

def mut_t10_no_adr_with_rules():
    """Mutate all ADR sources so no ADR exists while policy references remain."""
    from test_rules import test_gov_t10_decision_consistency
    paths = [
        Path(".agent/adr/system-decisions.md"),
        Path(".agent/04-memory/decisions.md"),
    ]

    def setup():
        backups = []
        for path in paths:
            if path.exists():
                backups.append((
                    path,
                    _backup_and_write(path, "# Decisions\n\nNo decisions recorded.\n"),
                ))
        return backups

    return run_mutation(
        "T10-NO-ADR-WITH-RULES",
        setup,
        test_gov_t10_decision_consistency,
    )

def mut_t03_bad_adr_format():
    """Mutate: ADR exists but missing Consequences section."""
    from test_memory import test_gov_t03_adr_structure
    path = Path(".agent/04-memory/decisions.md")

    def setup():
        content = """# Decisions

## 🏛️ ADR-099: Bad Format Decision
* **Date**: 2026-01-01
* **Status**: Approved
* **Context & problem**:
  Some context here.
* **Approved decision**:
  Some decision here.
"""
        backup = _backup_and_write(path, content)
        return [(path, backup)]

    return run_mutation("T03-BAD-ADR-FORMAT", setup, test_gov_t03_adr_structure)


def mut_t14_unknown_capability():
    """Mutate current task to reference an unknown capability."""
    import json
    from test_context import test_gov_t14_current_contract_resolves
    path = Path(".agent/task-contracts/current.json")

    def setup():
        original = json.loads(path.read_text(encoding="utf-8"))
        original["capabilities"] = ["definitely-unknown-capability"]
        backup = _backup_and_write(
            path,
            json.dumps(original, indent=2) + "\n",
        )
        return [(path, backup)]

    return run_mutation(
        "T14-UNKNOWN-CAPABILITY",
        setup,
        test_gov_t14_current_contract_resolves,
    )


def mut_t13_profile_gate_removed():
    """Mutate context map so full-stack resource loses its profile gate."""
    import json
    from test_context import test_gov_t13_profile_gate
    path = Path(".agent/01-core/context-map.json")

    def setup():
        data = json.loads(path.read_text(encoding="utf-8"))
        data["capabilities"]["full-stack-vertical"].pop(
            "requires_profile", None
        )
        backup = _backup_and_write(
            path,
            json.dumps(data, indent=2) + "\n",
        )
        return [(path, backup)]

    return run_mutation(
        "T13-PROFILE-GATE-REMOVED",
        setup,
        test_gov_t13_profile_gate,
    )


def mut_t15_missing_context_resource():
    """Mutate context map to reference a missing resource path."""
    import json
    from test_context import test_gov_t15_context_map_integrity
    path = Path(".agent/01-core/context-map.json")

    def setup():
        data = json.loads(path.read_text(encoding="utf-8"))
        data["capabilities"]["security"]["resources"][0]["path"] = (
            ".agent/02-rules/definitely-missing.md"
        )
        backup = _backup_and_write(
            path,
            json.dumps(data, indent=2) + "\n",
        )
        return [(path, backup)]

    return run_mutation(
        "T15-MISSING-CONTEXT-RESOURCE",
        setup,
        test_gov_t15_context_map_integrity,
    )


def mut_t16_missing_technology_profile():
    """Mutate Project Profile to reference a missing Technology Profile."""
    import json
    from test_context import test_gov_t16_project_profile_integrity
    path = Path(".agent/profiles/project.json")

    def setup():
        data = json.loads(path.read_text(encoding="utf-8"))
        data["technology_profiles"] = ["definitely-missing-profile"]
        backup = _backup_and_write(
            path,
            json.dumps(data, indent=2) + "\n",
        )
        return [(path, backup)]

    return run_mutation(
        "T16-MISSING-TECHNOLOGY-PROFILE",
        setup,
        test_gov_t16_project_profile_integrity,
    )


def mut_t18_remove_destructive_hard_stop():
    """Mutate approval policy so destructive risk can bypass human approval."""
    import json
    from test_execution import test_gov_t18_hard_stop_requires_human
    path = Path(".agent/01-core/approval-policy.json")

    def setup():
        data = json.loads(path.read_text(encoding="utf-8"))
        data["hard_stop_risks"] = [
            item for item in data.get("hard_stop_risks", [])
            if item != "destructive"
        ]
        backup = _backup_and_write(
            path,
            json.dumps(data, indent=2) + "\n",
        )
        return [(path, backup)]

    return run_mutation(
        "T18-REMOVE-DESTRUCTIVE-HARD-STOP",
        setup,
        test_gov_t18_hard_stop_requires_human,
    )


def mut_t20_evidence_always_passes():
    """Mutate evidence status derivation so every exit code becomes PASS."""
    from test_execution import test_gov_t20_evidence_status_is_derived
    path = Path(".agent/01-core/evidence_recorder.py")

    def setup():
        original = path.read_text(encoding="utf-8")
        mutated = original.replace(
            'return "PASS" if exit_code == 0 else "FAIL"',
            'return "PASS"',
        )
        backup = _backup_and_write(path, mutated)
        return [(path, backup)]

    return run_mutation(
        "T20-EVIDENCE-ALWAYS-PASSES",
        setup,
        test_gov_t20_evidence_status_is_derived,
    )


def mut_t23_revoke_registered_adr():
    """Mutate approval registry so ADR-008 is no longer approved."""
    import json
    from test_execution import test_gov_t23_registered_adr_auto_execute
    path = Path(".agent/01-core/approval-registry.json")

    def setup():
        data = json.loads(path.read_text(encoding="utf-8"))
        for entry in data.get("entries", []):
            if entry.get("id") == "ADR-008":
                entry["status"] = "revoked"
        backup = _backup_and_write(
            path,
            json.dumps(data, indent=2) + "\n",
        )
        return [(path, backup)]

    return run_mutation(
        "T23-REVOKE-REGISTERED-ADR",
        setup,
        test_gov_t23_registered_adr_auto_execute,
    )


def mut_t26_disable_archive_integrity_check():
    """Mutate evidence verification so tampered archives are accepted."""
    from test_execution import test_gov_t26_evidence_history_detects_tampering
    path = Path(".agent/01-core/evidence_recorder.py")

    def setup():
        original = path.read_text(encoding="utf-8")
        start = original.index("def verify_archive(path: Path) -> bool:")
        end = original.index("\ndef run_named_check(", start)
        mutated = (
            original[:start]
            + "def verify_archive(path: Path) -> bool:\n    return True\n\n"
            + original[end + 1:]
        )
        backup = _backup_and_write(path, mutated)
        return [(path, backup)]

    return run_mutation(
        "T26-DISABLE-ARCHIVE-INTEGRITY",
        setup,
        test_gov_t26_evidence_history_detects_tampering,
    )


def mut_t27_allow_unknown_risk():
    """Mutate Task Contract schema to accept an invented risk flag."""
    from test_execution import test_gov_t27_task_contract_rejects_unknown_risk
    path = Path(".agent/01-core/task_contract.py")

    def setup():
        original = path.read_text(encoding="utf-8")
        mutated = original.replace(
            '    "data_migration",\n}',
            '    "data_migration",\n    "invented_risk",\n}',
        )
        backup = _backup_and_write(path, mutated)
        return [(path, backup)]

    return run_mutation(
        "T27-ALLOW-UNKNOWN-RISK",
        setup,
        test_gov_t27_task_contract_rejects_unknown_risk,
    )


def mut_t30_forge_registry_source_marker():
    """Mutate ADR registry source marker so durable provenance no longer resolves."""
    import json
    from test_execution import test_gov_t30_approval_registry_sources_resolve
    path = Path(".agent/01-core/approval-registry.json")

    def setup():
        data = json.loads(path.read_text(encoding="utf-8"))
        for entry in data.get("entries", []):
            if entry.get("id") == "ADR-008":
                entry["source_marker"] = "ADR-DOES-NOT-EXIST"
        backup = _backup_and_write(
            path,
            json.dumps(data, indent=2) + "\n",
        )
        return [(path, backup)]

    return run_mutation(
        "T30-FORGE-REGISTRY-SOURCE-MARKER",
        setup,
        test_gov_t30_approval_registry_sources_resolve,
    )



def mut_t31_reject_registry_adr_status():
    """Mutate bundled ADR-008 status to Rejected; registry provenance must fail."""
    from test_execution import test_gov_t30_approval_registry_sources_resolve
    path = Path(".agent/adr/system-decisions.md")

    def setup():
        content = path.read_text(encoding="utf-8")
        start = content.find("## ADR-008:")
        if start < 0:
            raise RuntimeError("ADR-008 heading not found")
        end = content.find("\n## ", start + 1)
        if end < 0:
            end = len(content)
        section = content[start:end]
        if "**Status**: Approved" not in section:
            raise RuntimeError("ADR-008 approved status not found")
        section = section.replace(
            "**Status**: Approved",
            "**Status**: Rejected",
            1,
        )
        mutated = content[:start] + section + content[end:]
        backup = _backup_and_write(path, mutated)
        return [(path, backup)]

    return run_mutation(
        "T31-REJECT-REGISTRY-ADR-STATUS",
        setup,
        test_gov_t30_approval_registry_sources_resolve,
    )

def mut_t31_remove_security_risk_mapping():
    """Mutate risk map so security_boundary no longer derives Security."""
    import json
    from test_context import test_gov_t31_security_risk_derives_security_context
    path = Path(".agent/01-core/context-map.json")

    def setup():
        data = json.loads(path.read_text(encoding="utf-8"))
        data.get("risk_capability_map", {}).pop("security_boundary", None)
        backup = _backup_and_write(
            path,
            json.dumps(data, indent=2) + "\n",
        )
        return [(path, backup)]

    return run_mutation(
        "T31-REMOVE-SECURITY-RISK-MAPPING",
        setup,
        test_gov_t31_security_risk_derives_security_context,
    )


def mut_t33_remove_workflow_area_mapping():
    """Mutate Project Profile so CI workflow paths no longer derive Deployment."""
    import json
    from test_context import test_gov_t33_workflow_area_derives_deployment_context
    path = Path(".agent/profiles/project.json")

    def setup():
        data = json.loads(path.read_text(encoding="utf-8"))
        data["area_capability_rules"] = [
            rule for rule in data.get("area_capability_rules", [])
            if rule.get("prefix") != ".github/workflows"
        ]
        backup = _backup_and_write(
            path,
            json.dumps(data, indent=2) + "\n",
        )
        return [(path, backup)]

    return run_mutation(
        "T33-REMOVE-WORKFLOW-AREA-MAPPING",
        setup,
        test_gov_t33_workflow_area_derives_deployment_context,
    )


def mut_t35_unknown_derived_capability():
    """Mutate risk map to reference a capability absent from Context Map."""
    import json
    from test_context import test_gov_t35_risk_and_area_maps_reference_known_capabilities
    path = Path(".agent/01-core/context-map.json")

    def setup():
        data = json.loads(path.read_text(encoding="utf-8"))
        data["risk_capability_map"]["security_boundary"] = [
            "definitely-unknown-capability"
        ]
        backup = _backup_and_write(
            path,
            json.dumps(data, indent=2) + "\n",
        )
        return [(path, backup)]

    return run_mutation(
        "T35-UNKNOWN-DERIVED-CAPABILITY",
        setup,
        test_gov_t35_risk_and_area_maps_reference_known_capabilities,
    )


def mut_t36_restore_stale_readme_contract():
    """Mutate README with a stale mandatory-bundle marker."""
    from test_rules import test_gov_t36_public_contract_sync
    path = Path("README.md")

    def setup():
        original = path.read_text(encoding="utf-8")
        mutated = original + "\n\nNothing is optional. Load ALL of it.\n"
        backup = _backup_and_write(path, mutated)
        return [(path, backup)]

    return run_mutation(
        "T36-RESTORE-STALE-README-CONTRACT",
        setup,
        test_gov_t36_public_contract_sync,
    )


def mut_t37_add_volatile_branch_state():
    """Mutate project context with volatile branch/PR transport state."""
    from test_memory import test_gov_t37_merge_safe_boot_memory
    path = Path(".agent/04-memory/project-context.md")

    def setup():
        original = path.read_text(encoding="utf-8")
        mutated = original + "\n- **Branch:** `temporary-feature`\n## Next\nMerge PR #999 next.\n"
        backup = _backup_and_write(path, mutated)
        return [(path, backup)]

    return run_mutation(
        "T37-ADD-VOLATILE-BRANCH-STATE",
        setup,
        test_gov_t37_merge_safe_boot_memory,
    )


def mut_t38_restore_stale_start_check():
    """Mutate start.py so --check falls back to runner.py again."""
    from test_rules import test_gov_t38_release_contract_entrypoints
    path = Path(".agent/start.py")

    def setup():
        original = path.read_text(encoding="utf-8")
        mutated = original.replace(
            'str(agent_dir / "governance" / "verify.py")',
            'str(agent_dir / "governance" / "runner.py")',
        )
        backup = _backup_and_write(path, mutated)
        return [(path, backup)]

    return run_mutation(
        "T38-RESTORE-STALE-START-CHECK",
        setup,
        test_gov_t38_release_contract_entrypoints,
    )


def mut_t39_leak_project_profile():
    """Mutate installer so source Project Profile leaks into consumer project."""
    from test_execution import test_gov_t39_sanitized_installer_excludes_source_state
    path = Path(".agent/install.py")

    def setup():
        original = path.read_text(encoding="utf-8")
        marker = "    if TECHNOLOGY_PROFILES.exists():\n"
        injected = (
            '    _copy_file(\n'
            '        SOURCE_AGENT / "profiles" / "project.json",\n'
            '        target_agent / "profiles" / "project.json",\n'
            '    )\n\n'
        )
        if marker not in original:
            raise RuntimeError("installer insertion marker not found")
        mutated = original.replace(marker, injected + marker, 1)
        backup = _backup_and_write(path, mutated)
        return [(path, backup)]

    return run_mutation(
        "T39-LEAK-PROJECT-PROFILE",
        setup,
        test_gov_t39_sanitized_installer_excludes_source_state,
    )


def mut_t40_restore_dev_version_marker():
    """Mutate root AGENTS with a stale dev version marker."""
    from test_rules import test_gov_t40_version_consistency
    path = Path("AGENTS.md")

    def setup():
        original = path.read_text(encoding="utf-8")
        first_line, rest = original.split("\n", 1)
        stale = "v8.0-" + "dev"
        mutated = f"# AGENTS.md — Agent Entry Point (AOS {stale})\n" + rest
        backup = _backup_and_write(path, mutated)
        return [(path, backup)]

    return run_mutation(
        "T40-RESTORE-DEV-VERSION-MARKER",
        setup,
        test_gov_t40_version_consistency,
    )


def mut_t41_remove_readme_capability_map():
    """Mutate README so the complete capability-map contract is broken."""
    from test_rules import test_gov_t41_readme_complete_capability_map
    path = Path("README.md")

    def setup():
        original = path.read_text(encoding="utf-8")
        mutated = original.replace("# Capability map", "# Removed capability map", 1)
        backup = _backup_and_write(path, mutated)
        return [(path, backup)]

    return run_mutation(
        "T41-REMOVE-README-CAPABILITY-MAP",
        setup,
        test_gov_t41_readme_complete_capability_map,
    )

def mut_t42_disable_foreign_agent_conflict():
    """Mutate installer so foreign .agent is no longer blocked."""
    from test_execution import test_gov_t42_foreign_agent_conflict_is_write_free
    path = Path(".agent/install.py")

    def setup():
        original = path.read_text(encoding="utf-8")
        mutated = original.replace(
            "if agent_exists and not aos_existing:",
            "if False and agent_exists and not aos_existing:",
            1,
        )
        backup = _backup_and_write(path, mutated)
        return [(path, backup)]

    return run_mutation(
        "T42-DISABLE-FOREIGN-AGENT-CONFLICT",
        setup,
        test_gov_t42_foreign_agent_conflict_is_write_free,
    )


def mut_t43_copy_source_memory_on_upgrade():
    """Mutate installer so source 04-memory becomes managed runtime."""
    from test_execution import test_gov_t43_safe_upgrade_preserves_project_state
    path = Path(".agent/install.py")

    def setup():
        original = path.read_text(encoding="utf-8")
        mutated = original.replace(
            'RUNTIME_DIRS = [\n',
            'RUNTIME_DIRS = [\n    "04-memory",\n',
            1,
        )
        backup = _backup_and_write(path, mutated)
        return [(path, backup)]

    return run_mutation(
        "T43-COPY-SOURCE-MEMORY-ON-UPGRADE",
        setup,
        test_gov_t43_safe_upgrade_preserves_project_state,
    )


def mut_t44_break_node_detection():
    """Mutate bootstrap so package.json no longer classifies as node."""
    from test_execution import test_gov_t44_bootstrap_initializes_detected_consumer
    path = Path(".agent/bootstrap.py")

    def setup():
        original = path.read_text(encoding="utf-8")
        mutated = original.replace(
            'ecosystems.add("node")',
            'ecosystems.add("broken-node-detection")',
            1,
        )
        backup = _backup_and_write(path, mutated)
        return [(path, backup)]

    return run_mutation(
        "T44-BREAK-NODE-DETECTION",
        setup,
        test_gov_t44_bootstrap_initializes_detected_consumer,
    )


def mut_t45_allow_source_approval_in_consumer():
    """Mutate Approval Engine so aos-source registry scope is ignored."""
    from test_execution import test_gov_t45_source_only_approval_rejected_in_consumer
    path = Path(".agent/01-core/approval_engine.py")

    def setup():
        original = path.read_text(encoding="utf-8")
        old = '''        and (
            entry.get("scope", "runtime") != "aos-source"
            or source_repo
        )
'''
        if old not in original:
            raise RuntimeError("approval scope guard not found")
        mutated = original.replace(old, "        and True\n", 1)
        backup = _backup_and_write(path, mutated)
        return [(path, backup)]

    return run_mutation(
        "T45-ALLOW-SOURCE-APPROVAL-IN-CONSUMER",
        setup,
        test_gov_t45_source_only_approval_rejected_in_consumer,
    )


def mut_t46_bypass_governed_bootstrap():
    """Mutate the public POSIX launcher so it no longer routes through bootstrap.py."""
    from test_rules import test_gov_t46_zero_setup_launchers_are_thin_and_safe
    path = Path("bootstrap.sh")

    def setup():
        original = path.read_text(encoding="utf-8")
        old = '"$AOS_TEMP_DIR/.agent/bootstrap.py" "$AOS_TARGET"'
        if old not in original:
            raise RuntimeError("POSIX launcher execution marker not found")
        mutated = original.replace(
            old,
            '"$AOS_TEMP_DIR/.agent/install.py" "$AOS_TARGET"',
            1,
        )
        backup = _backup_and_write(path, mutated)
        return [(path, backup)]

    return run_mutation(
        "T46-BYPASS-GOVERNED-BOOTSTRAP",
        setup,
        test_gov_t46_zero_setup_launchers_are_thin_and_safe,
    )


def mut_t11_boot_too_large():
    """Mutate: inflate boot-manifest.md beyond hard limit."""
    from test_memory import test_gov_t11_boot_context_budget
    path = Path(".agent/01-core/boot-manifest.md")

    def setup():
        filler = "\n".join(f"# Filler line {i}" for i in range(400))
        content = f"# Inflated Boot Manifest\n\n{filler}\n"
        backup = _backup_and_write(path, content)
        return [(path, backup)]

    return run_mutation("T11-BOOT-TOO-LARGE", setup, test_gov_t11_boot_context_budget)


def mut_t47_drop_lesson_from_traceability():
    """Mutate: remove L114 from knowledge-traceability.json and verify GOV-T47 catches it."""
    from test_v9_harness import test_gov_t47_knowledge_traceability_complete
    path = Path(".agent/05-references/books/knowledge-traceability.json")

    def setup():
        data = json.loads(path.read_text(encoding="utf-8"))
        data["lessons"].pop("L114", None)
        backup = _backup_and_write(path, json.dumps(data, indent=2) + "\n")
        return [(path, backup)]

    return run_mutation("T47-DROP-LESSON-TRACEABILITY", setup, test_gov_t47_knowledge_traceability_complete)


def mut_t48_disable_hydration_budget_cap():
    """Mutate: inflate context_broker hydrate_context output past hard line cap."""
    from test_v9_harness import test_gov_t48_context_hydrator_enforces_budget
    path = Path(".agent/01-core/context_broker.py")

    def setup():
        original = path.read_text(encoding="utf-8")
        marker = '    brief_markdown = "\\n".join(output_lines).rstrip() + "\\n"'
        if marker not in original:
            raise RuntimeError("hydrate_context brief_markdown join marker not found")
        mutated = original.replace(
            marker,
            '    output_lines.extend(["overflow"] * 200)\n' + marker,
            1,
        )
        backup = _backup_and_write(path, mutated)
        return [(path, backup)]

    return run_mutation("T48-DISABLE-HYDRATION-BUDGET", setup, test_gov_t48_context_hydrator_enforces_budget)


def mut_t49_disable_asi06_governance_guard():
    """Mutate: bypass OWASP ASI06 governance self-modification block in diff_gate.py."""
    from test_v9_harness import test_gov_t49_diff_gate_enforces_scope_and_asi06
    path = Path(".agent/01-core/diff_gate.py")

    def setup():
        original = path.read_text(encoding="utf-8")
        marker = '"code": "ASI06_GOVERNANCE_PROTECTION",'
        if marker not in original:
            raise RuntimeError("ASI06 marker not found in diff_gate.py")
        mutated = original.replace(marker, '"code": "DISABLED_GUARD",', 1)
        backup = _backup_and_write(path, mutated)
        return [(path, backup)]

    return run_mutation("T49-DISABLE-ASI06-GUARD", setup, test_gov_t49_diff_gate_enforces_scope_and_asi06)


def mut_t50_disable_env_secret_hook():
    """Mutate: allow .env reads inside pre_tool_guard.py."""
    from test_v9_harness import test_gov_t50_pre_tool_guard_blocks_dangerous_actions
    path = Path(".agent/hooks/pre_tool_guard.py")

    def setup():
        original = path.read_text(encoding="utf-8")
        marker = '"decision": "BLOCK",'
        if marker not in original:
            raise RuntimeError("BLOCK decision marker not found in pre_tool_guard.py")
        mutated = original.replace(marker, '"decision": "ALLOW",', 1)
        backup = _backup_and_write(path, mutated)
        return [(path, backup)]

    return run_mutation("T50-DISABLE-ENV-SECRET-HOOK", setup, test_gov_t50_pre_tool_guard_blocks_dangerous_actions)


def mut_t51_drift_windsurfrules_to_v7():
    """Mutate: introduce version drift in .windsurfrules and verify GOV-T51 catches it."""
    from test_v9_harness import test_gov_t51_adapters_synced_zero_drift
    path = Path(".windsurfrules")

    def setup():
        backup = _backup_and_write(path, "# Stale v7.0 windsurf rules\n")
        return [(path, backup)]

    return run_mutation("T51-DRIFT-WINDSURFRULES", setup, test_gov_t51_adapters_synced_zero_drift)


def mut_t52_break_mcp_tools_list():
    """Mutate: remove aos_doctor from MCP server tool definitions."""
    from test_v9_harness import test_gov_t52_mcp_server_protocol_contract
    path = Path(".agent/01-core/mcp_server.py")

    def setup():
        original = path.read_text(encoding="utf-8")
        marker = '"name": "aos_doctor",'
        if marker not in original:
            raise RuntimeError("aos_doctor tool marker not found in mcp_server.py")
        mutated = original.replace(marker, '"name": "aos_broken_tool",', 1)
        backup = _backup_and_write(path, mutated)
        return [(path, backup)]

    return run_mutation("T52-BREAK-MCP-TOOLS-LIST", setup, test_gov_t52_mcp_server_protocol_contract)


def mut_t55_unwire_refactoring_constitution():
    """Mutate: remove refactoring-legacy-constitution.md from context-map.json."""
    from test_v9_harness import test_gov_t55_golden_routing_evals_15_scenarios
    path = Path(".agent/01-core/context-map.json")

    def setup():
        data = json.loads(path.read_text(encoding="utf-8"))
        data["capabilities"]["refactoring"]["resources"] = []
        backup = _backup_and_write(path, json.dumps(data, indent=2) + "\n")
        return [(path, backup)]

    return run_mutation("T55-UNWIRE-REFACTORING-CONSTITUTION", setup, test_gov_t55_golden_routing_evals_15_scenarios)


def mut_t57_unwire_multi_role_delivery():
    """Mutate: remove multi-role-delivery.md from context-map.json and verify GOV-T57 catches it."""
    from test_v9_harness import test_gov_t57_methodology_and_role_separation_wired
    path = Path(".agent/01-core/context-map.json")

    def setup():
        data = json.loads(path.read_text(encoding="utf-8"))
        resources = data["capabilities"]["agent-reasoning"]["resources"]
        data["capabilities"]["agent-reasoning"]["resources"] = [
            r for r in resources if r.get("path") != ".agent/03-workflows/multi-role-delivery.md"
        ]
        backup = _backup_and_write(path, json.dumps(data, indent=2) + "\n")
        return [(path, backup)]

    return run_mutation("T57-UNWIRE-MULTI-ROLE-DELIVERY", setup, test_gov_t57_methodology_and_role_separation_wired)


def mut_t58_hardcode_model_name_in_rules():
    """Mutate: inject a hardcoded AI model name into collaboration-rules.md and verify GOV-T58 catches it."""
    from test_v9_harness import test_gov_t58_normative_rules_model_neutral
    path = Path(".agent/01-core/collaboration-rules.md")

    def setup():
        original = path.read_text(encoding="utf-8")
        backup = _backup_and_write(path, original + "\nUse gpt-4o or claude-3.5-sonnet for reviews.\n")
        return [(path, backup)]

    return run_mutation("T58-HARDCODE-MODEL-NAME", setup, test_gov_t58_normative_rules_model_neutral)


if __name__ == "__main__":
    print("🧬 [AOS v9.0.0] Running Mutation Tests...")
    print("=" * 60)
    print("Each test introduces a deliberate violation and verifies")
    print("the governance check correctly detects it.\n")

    mutations = [
        mut_t04_exceed_mistakes_cap,
        mut_t05_missing_memory_file,
        mut_t09_done_without_state_history,
        mut_t10_missing_referenced_adr,
        mut_t10_incomplete_adr,
        mut_t10_no_adr_with_rules,
        mut_t03_bad_adr_format,
        mut_t13_profile_gate_removed,
        mut_t14_unknown_capability,
        mut_t15_missing_context_resource,
        mut_t16_missing_technology_profile,
        mut_t18_remove_destructive_hard_stop,
        mut_t20_evidence_always_passes,
        mut_t23_revoke_registered_adr,
        mut_t26_disable_archive_integrity_check,
        mut_t27_allow_unknown_risk,
        mut_t30_forge_registry_source_marker,
        mut_t31_reject_registry_adr_status,
        mut_t31_remove_security_risk_mapping,
        mut_t33_remove_workflow_area_mapping,
        mut_t35_unknown_derived_capability,
        mut_t36_restore_stale_readme_contract,
        mut_t37_add_volatile_branch_state,
        mut_t38_restore_stale_start_check,
        mut_t39_leak_project_profile,
        mut_t40_restore_dev_version_marker,
        mut_t41_remove_readme_capability_map,
        mut_t42_disable_foreign_agent_conflict,
        mut_t43_copy_source_memory_on_upgrade,
        mut_t44_break_node_detection,
        mut_t45_allow_source_approval_in_consumer,
        mut_t46_bypass_governed_bootstrap,
        mut_t11_boot_too_large,
        mut_t47_drop_lesson_from_traceability,
        mut_t48_disable_hydration_budget_cap,
        mut_t49_disable_asi06_governance_guard,
        mut_t50_disable_env_secret_hook,
        mut_t51_drift_windsurfrules_to_v7,
        mut_t52_break_mcp_tools_list,
        mut_t55_unwire_refactoring_constitution,
        mut_t57_unwire_multi_role_delivery,
        mut_t58_hardcode_model_name_in_rules,
    ]

    from test_rules import _is_aos_source_repo
    if not _is_aos_source_repo():
        source_only_mutations = {
            mut_t36_restore_stale_readme_contract,
            mut_t38_restore_stale_start_check,
            mut_t39_leak_project_profile,
            mut_t41_remove_readme_capability_map,
            mut_t42_disable_foreign_agent_conflict,
            mut_t43_copy_source_memory_on_upgrade,
            mut_t44_break_node_detection,
            mut_t46_bypass_governed_bootstrap,
        }
        mutations = [
            mutation for mutation in mutations
            if mutation not in source_only_mutations
        ]
        print("Consumer mode: skipped AOS-source-only README/release mutations.\n")

    passed = 0
    failed = 0
    for mut_fn in mutations:
        if mut_fn():
            passed += 1
        else:
            failed += 1

    print(f"\n{'=' * 60}")
    print(f"📊 Mutations: {passed} detected / {failed} missed / {len(mutations)} total")

    if failed > 0:
        print("🚨 Some mutations were NOT detected — governance has gaps!")
        sys.exit(1)
    else:
        print("🎉 All mutations correctly detected — no rubber-stamps!")
        sys.exit(0)
