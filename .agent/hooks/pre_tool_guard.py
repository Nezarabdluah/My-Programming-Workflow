"""AOS v9.0 Runtime Pre-Tool Safety Guard Hook.

Designed for Claude Code / Cursor PreToolUse hooks and direct CLI evaluation.
Deterministically blocks (exit code 2):
  - Reading/writing secret environment or private-key files (.env, *.pem, *.key)
  - Destructive shell commands (rm -rf /, force-push to main, git reset --hard, DROP DATABASE)
  - Uncontrolled subagent full-file overwrites on large files (>500 lines)
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

SENSITIVE_FILE_PATTERNS = [
    re.compile(r"(^|[\\/])\.env($|\.(?!example$))", re.IGNORECASE),
    re.compile(r"(^|[\\/])(id_rsa|id_ed25519|id_dsa)$", re.IGNORECASE),
    re.compile(r"\.(pem|key|p12|pfx|keystore)$", re.IGNORECASE),
    re.compile(r"(^|[\\/])credentials\.json$", re.IGNORECASE),
]

DESTRUCTIVE_CMD_PATTERNS = [
    ("rm_rf_root_or_home", re.compile(r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f[a-zA-Z]*\s+(/|~|\$HOME|\*)(?:\s|$|;|&&|\|)")),
    ("force_push_main", re.compile(r"\bgit\s+push\b.*(--force|-f)\b.*\b(main|master)\b")),
    ("git_reset_hard", re.compile(r"\bgit\s+reset\s+--hard\b")),
    ("drop_database_or_table", re.compile(r"\bDROP\s+(DATABASE|SCHEMA|TABLE)\b", re.IGNORECASE)),
    ("format_or_mkfs", re.compile(r"\b(mkfs\.|dd\s+if=/dev/zero|format\s+[a-z]:)", re.IGNORECASE)),
]


def evaluate_tool_call(
    tool_name: str,
    tool_input: dict,
    *,
    is_subagent: bool = False,
) -> dict:
    """Return {'decision': 'ALLOW'|'BLOCK', 'reason': str}."""
    name = (tool_name or "").strip().lower()
    payload = tool_input if isinstance(tool_input, dict) else {}

    # 1. Inspect file path arguments
    file_path = str(
        payload.get("file_path")
        or payload.get("path")
        or payload.get("target_file")
        or ""
    ).strip()

    if file_path:
        for pat in SENSITIVE_FILE_PATTERNS:
            if pat.search(file_path):
                return {
                    "decision": "BLOCK",
                    "code": "SENSITIVE_FILE_ACCESS",
                    "reason": f"AOS Pre-Tool Guard blocked access to secret/credential file: {file_path}",
                }

        # Subagent safety rule (Learned Mistake #01): block blind full overwrite on large files
        if is_subagent and name in {"write", "write_to_file", "create_file"}:
            target = Path(file_path)
            if target.exists() and target.is_file():
                line_count = len(target.read_text(encoding="utf-8", errors="ignore").splitlines())
                if line_count > 500:
                    return {
                        "decision": "BLOCK",
                        "code": "SUBAGENT_LARGE_OVERWRITE",
                        "reason": (
                            f"Subagent blocked from full-file overwrite on {file_path} "
                            f"({line_count} lines > 500-line safety cap). Use surgical edits."
                        ),
                    }

    # 2. Inspect shell commands
    command = str(payload.get("command") or payload.get("cmd") or "").strip()
    if command:
        for rule_id, pat in DESTRUCTIVE_CMD_PATTERNS:
            if pat.search(command):
                return {
                    "decision": "BLOCK",
                    "code": f"DESTRUCTIVE_COMMAND:{rule_id}",
                    "reason": f"AOS Pre-Tool Guard blocked destructive command ({rule_id}): {command[:120]}",
                }

    return {"decision": "ALLOW", "code": "OK", "reason": "Passed AOS Pre-Tool Guard."}


def main() -> int:
    is_subagent = os.environ.get("AOS_SUBAGENT", "").strip() in {"1", "true", "yes"}
    raw = ""
    if not sys.stdin.isatty():
        raw = sys.stdin.read().strip()

    if raw:
        try:
            event = json.loads(raw)
        except json.JSONDecodeError:
            print(json.dumps({"decision": "ALLOW", "reason": "Non-JSON hook payload ignored."}))
            return 0
        tool_name = str(event.get("tool_name") or event.get("tool") or "")
        tool_input = event.get("tool_input") or event.get("input") or {}
    elif len(sys.argv) >= 3:
        tool_name = sys.argv[1]
        tool_input = json.loads(sys.argv[2])
    else:
        print(json.dumps({"decision": "ALLOW", "reason": "No tool event supplied."}))
        return 0

    result = evaluate_tool_call(tool_name, tool_input, is_subagent=is_subagent)
    if result["decision"] == "BLOCK":
        sys.stderr.write(result["reason"] + "\n")
        print(json.dumps(result, indent=2))
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
