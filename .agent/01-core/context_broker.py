"""AOS v9.0 Context Broker & Hydrator.

Deterministically resolves explicit, risk-derived, and affected-area-derived
capabilities into the minimum resource set, and hydrates a token-budgeted
Mission Brief with anchor extraction so agents receive actionable directives
without Rule Bloat or Context Rot.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(".")
DEFAULT_MAP = ROOT / ".agent/01-core/context-map.json"
DEFAULT_PROJECT = ROOT / ".agent/profiles/project.json"
DEFAULT_TASK = ROOT / ".agent/task-contracts/current.json"

DEFAULT_BUDGET_LINES = {
    "simple": 180,
    "medium": 360,
    "sensitive": 620,
}

KIND_ORDER = {
    "constitution": 0,
    "rule": 1,
    "workflow": 2,
    "reference": 3,
}

MAX_ANCHOR_LINES = 45


class ContextBrokerError(ValueError):
    pass


def load_json(path: Path) -> dict:
    if not path.exists():
        raise ContextBrokerError(f"Missing contract: {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ContextBrokerError(f"Invalid JSON in {path}: {exc}") from exc


def _active_profiles(project: dict) -> set[str]:
    profiles = project.get("technology_profiles", [])
    if not isinstance(profiles, list):
        raise ContextBrokerError("project.technology_profiles must be a list")
    return {str(profile) for profile in profiles}


def _normalize_path(value: str) -> str:
    return value.replace("\\", "/").rstrip("/")


def derive_capabilities(
    task: dict,
    project: dict,
    context_map: dict,
) -> tuple[list[str], dict]:
    declared = task.get("capabilities", [])
    if not isinstance(declared, list):
        raise ContextBrokerError("task.capabilities must be a list")

    effective: list[str] = []
    sources: dict[str, list[str]] = {}

    def add(capability: str, source: str) -> None:
        if not isinstance(capability, str) or not capability.strip():
            raise ContextBrokerError("capability must be a non-empty string")
        if capability not in effective:
            effective.append(capability)
        sources.setdefault(capability, [])
        if source not in sources[capability]:
            sources[capability].append(source)

    for capability in declared:
        add(capability, "explicit")

    risk = task.get("risk", {})
    if not isinstance(risk, dict):
        raise ContextBrokerError("task.risk must be an object")
    risk_map = context_map.get("risk_capability_map", {})
    if not isinstance(risk_map, dict):
        raise ContextBrokerError(
            "context-map.risk_capability_map must be an object"
        )
    for risk_key, capabilities in risk_map.items():
        if risk.get(risk_key) is True:
            if not isinstance(capabilities, list):
                raise ContextBrokerError(
                    f"risk capability mapping must be a list: {risk_key}"
                )
            for capability in capabilities:
                add(capability, f"risk:{risk_key}")

    affected_areas = task.get("affected_areas", [])
    if not isinstance(affected_areas, list):
        raise ContextBrokerError("task.affected_areas must be a list")
    area_rules = project.get("area_capability_rules", [])
    if not isinstance(area_rules, list):
        raise ContextBrokerError("project.area_capability_rules must be a list")

    for area in affected_areas:
        if not isinstance(area, str) or not area.strip():
            raise ContextBrokerError("affected area must be a non-empty string")
        normalized_area = _normalize_path(area)
        for rule in area_rules:
            if not isinstance(rule, dict):
                raise ContextBrokerError(
                    "area capability rule must be an object"
                )
            prefix = rule.get("prefix")
            capabilities = rule.get("capabilities", [])
            if not isinstance(prefix, str) or not prefix.strip():
                raise ContextBrokerError(
                    "area capability rule prefix is invalid"
                )
            if not isinstance(capabilities, list):
                raise ContextBrokerError(
                    "area capability rule capabilities must be a list"
                )
            normalized_prefix = _normalize_path(prefix)
            matches = (
                normalized_area == normalized_prefix
                or normalized_area.startswith(normalized_prefix + "/")
            )
            if matches:
                for capability in capabilities:
                    add(capability, f"area:{normalized_prefix}")

    return effective, sources


def resolve_context(task: dict, project: dict, context_map: dict) -> dict:
    classification = task.get("classification")
    if classification not in {"simple", "medium", "sensitive"}:
        raise ContextBrokerError(
            "task.classification must be one of: simple, medium, sensitive"
        )

    declared = task.get("capabilities", [])
    effective, sources = derive_capabilities(task, project, context_map)
    registry = context_map.get("capabilities", {})
    if not isinstance(registry, dict):
        raise ContextBrokerError("context-map.capabilities must be an object")

    profiles = _active_profiles(project)
    selected = []
    skipped = []
    seen = set()

    for capability in effective:
        if capability not in registry:
            raise ContextBrokerError(f"Unknown capability: {capability}")
        definition = registry[capability]
        required_profile = definition.get("requires_profile")
        if required_profile and required_profile not in profiles:
            skipped.append({
                "capability": capability,
                "reason": f"requires profile: {required_profile}",
                "sources": sources.get(capability, []),
            })
            continue
        priority = int(definition.get("priority", 5))
        for resource in definition.get("resources", []):
            path = resource.get("path")
            mode = resource.get("mode")
            key = (path, mode, tuple(resource.get("anchors", [])))
            if key in seen:
                continue
            seen.add(key)
            selected.append({
                "capability": capability,
                "priority": priority,
                "capability_sources": sources.get(capability, []),
                **resource,
            })

    budget_map = context_map.get("budget_lines", DEFAULT_BUDGET_LINES)
    budget_lines = int(
        budget_map.get(classification, DEFAULT_BUDGET_LINES[classification])
    )

    return {
        "task_id": task.get("task_id"),
        "classification": classification,
        "budget_lines": budget_lines,
        "active_profiles": sorted(profiles),
        "declared_capabilities": declared,
        "effective_capabilities": effective,
        "capabilities": effective,
        "capability_sources": sources,
        "resources": selected,
        "skipped": skipped,
    }


def extract_anchor_sections(
    text: str,
    anchors: list[str],
    *,
    max_lines_per_anchor: int = MAX_ANCHOR_LINES,
) -> list[str]:
    """Extract only matching markdown sections for requested anchors."""
    lines = text.splitlines()
    extracted: list[str] = []
    matched_indices: set[int] = set()

    for anchor in anchors:
        for idx, line in enumerate(lines):
            if idx in matched_indices:
                continue
            stripped = line.strip()
            if anchor not in line:
                continue
            if not stripped.startswith("#"):
                continue
            heading_level = len(stripped) - len(stripped.lstrip("#"))
            section = [line]
            matched_indices.add(idx)
            for nxt in range(idx + 1, len(lines)):
                cand = lines[nxt]
                cand_stripped = cand.strip()
                if cand_stripped.startswith("#"):
                    nxt_level = len(cand_stripped) - len(cand_stripped.lstrip("#"))
                    if nxt_level <= heading_level:
                        break
                section.append(cand)
                if len(section) >= max_lines_per_anchor:
                    section.append("... [anchor excerpt capped for context hygiene]")
                    break
            extracted.extend(section)
            extracted.append("")

    return extracted


def hydrate_context(
    task: dict,
    project: dict,
    context_map: dict,
    *,
    root: Path = ROOT,
    max_lines: int | None = None,
) -> dict:
    """Resolve and hydrate a deduplicated, budget-enforced Mission Brief."""
    resolved = resolve_context(task, project, context_map)
    budget = int(max_lines if max_lines is not None else resolved["budget_lines"])

    # Deterministic priority sort: security first, then constitutions/rules/workflows/refs
    ordered = sorted(
        resolved["resources"],
        key=lambda r: (
            int(r.get("priority", 5)),
            KIND_ORDER.get(r.get("kind", "reference"), 9),
            r.get("path", ""),
        ),
    )

    header = [
        f"# AOS Mission Brief — {resolved.get('task_id') or 'task'}",
        f"- **Classification:** `{resolved['classification']}` | **Budget:** `{budget} lines`",
        f"- **Capabilities:** {', '.join(resolved['effective_capabilities']) or 'none'}",
        "",
    ]

    output_lines = list(header)
    hydrated_sources: list[dict] = []
    truncated: list[dict] = []
    seen_directives: set[str] = set()

    for resource in ordered:
        rel_path = resource["path"]
        file_path = root / rel_path
        if not file_path.exists():
            truncated.append({"path": rel_path, "reason": "missing_file"})
            continue

        raw_text = file_path.read_text(encoding="utf-8", errors="ignore")
        mode = resource.get("mode", "load")
        anchors = resource.get("anchors", [])
        if mode == "grep" and anchors:
            candidate_lines = extract_anchor_sections(raw_text, anchors)
        else:
            candidate_lines = raw_text.splitlines()

        # Deduplicate exact directive lines across overlapping rules/constitutions
        clean_lines: list[str] = []
        for line in candidate_lines:
            norm = line.strip()
            if not norm:
                if clean_lines and clean_lines[-1] != "":
                    clean_lines.append("")
                continue
            if norm.startswith(">") and "AOS v" in norm:
                continue
            if len(norm) > 25 and norm in seen_directives:
                continue
            if len(norm) > 25:
                seen_directives.add(norm)
            clean_lines.append(line)

        remaining = budget - len(output_lines)
        if remaining <= 4:
            truncated.append({
                "path": rel_path,
                "capability": resource["capability"],
                "reason": "budget_exhausted",
            })
            continue

        tag = f" (anchors: {', '.join(anchors)})" if anchors else ""
        block_header = [f"## Source: `{rel_path}` [{resource['capability']}]{tag}"]
        available_body = remaining - len(block_header) - 1
        was_capped = len(clean_lines) > available_body
        body = clean_lines[:available_body]
        if was_capped:
            body.append("... [capped by AOS Context Budget]")
            truncated.append({
                "path": rel_path,
                "capability": resource["capability"],
                "reason": "partial_cap",
                "included_lines": len(body),
                "total_lines": len(clean_lines),
            })

        output_lines.extend(block_header)
        output_lines.extend(body)
        output_lines.append("")
        hydrated_sources.append({
            "path": rel_path,
            "capability": resource["capability"],
            "kind": resource.get("kind"),
            "mode": mode,
            "anchors": anchors,
            "included_lines": len(body),
        })

    brief_markdown = "\n".join(output_lines).rstrip() + "\n"
    return {
        **resolved,
        "budget_lines": budget,
        "total_lines": len(output_lines),
        "hydrated_sources": hydrated_sources,
        "truncated": truncated,
        "brief_markdown": brief_markdown,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Resolve or hydrate AOS task context")
    parser.add_argument("--task", default=str(DEFAULT_TASK))
    parser.add_argument("--project", default=str(DEFAULT_PROJECT))
    parser.add_argument("--map", dest="context_map", default=str(DEFAULT_MAP))
    parser.add_argument("--hydrate", action="store_true", help="Output JSON with hydrated brief")
    parser.add_argument("--brief", action="store_true", help="Output pure Markdown Mission Brief")
    parser.add_argument("--max-lines", type=int, default=None)
    args = parser.parse_args()

    try:
        task = load_json(Path(args.task))
        project = load_json(Path(args.project))
        context_map = load_json(Path(args.context_map))
        if args.hydrate or args.brief:
            result = hydrate_context(
                task,
                project,
                context_map,
                max_lines=args.max_lines,
            )
            if args.brief:
                print(result["brief_markdown"])
                return 0
            print(json.dumps({"status": "PASS", "context": result}, indent=2, ensure_ascii=False))
            return 0
        result = resolve_context(task, project, context_map)
    except ContextBrokerError as exc:
        print(json.dumps({"status": "FAIL", "error": str(exc)}, indent=2))
        return 1

    print(json.dumps({"status": "PASS", "context": result}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
