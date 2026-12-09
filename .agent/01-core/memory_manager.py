"""AOS v9.0 Living Memory Manager — Mistake Auto-Escalation, Archiving & Checkpoints.

Turns the prose contracts in `learned-mistakes.md` and `end-session.md` into
deterministic executable operations:
  - record_mistake(): adds/increments mistakes, auto-escalates at 3/3 into a
    structured escalation proposal, and keeps newest on top (Lost-in-the-Middle guard).
  - prune_stale_mistakes(): archives mistakes older than 30 days without repetition
    into `mistakes-archive.md`.
  - create_checkpoint(): captures a compact, merge-safe session handoff snapshot.
"""

from __future__ import annotations

import argparse
import json
import re
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(".")
MISTAKES_PATH = Path(".agent/04-memory/learned-mistakes.md")
ARCHIVE_PATH = Path(".agent/04-memory/mistakes-archive.md")
CHECKPOINTS_DIR = Path(".agent/04-memory/checkpoints")

ROW_RE = re.compile(
    r"^\|\s*(\d+)\s*\|\s*(\d{4}-\d{2}-\d{2})\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*(\d+)/3\s*\|$"
)


def parse_mistakes(path: Path = MISTAKES_PATH) -> list[dict]:
    if not path.exists():
        return []
    rows: list[dict] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        m = ROW_RE.match(line.strip())
        if m:
            rows.append({
                "id": int(m.group(1)),
                "date": m.group(2),
                "type": m.group(3).strip(),
                "mistake": m.group(4).strip(),
                "fix": m.group(5).strip(),
                "count": int(m.group(6)),
            })
    return rows


def record_mistake(
    *,
    mistake: str,
    fix: str,
    mistake_type: str = "[Type B]",
    root: Path = ROOT,
    today: str | None = None,
) -> dict:
    """Add a new mistake or increment an existing matching entry; flag escalation at 3/3."""
    mistakes_file = root / MISTAKES_PATH
    if not mistakes_file.exists():
        raise FileNotFoundError(f"Missing {mistakes_file}")

    today_str = today or date.today().isoformat()
    text = mistakes_file.read_text(encoding="utf-8")
    lines = text.splitlines()
    existing = parse_mistakes(mistakes_file)

    norm_new = mistake.strip().lower()
    matched = None
    for row in existing:
        if row["mistake"].lower() == norm_new or norm_new in row["mistake"].lower():
            matched = row
            break

    escalated = False
    if matched:
        matched["count"] = min(3, matched["count"] + 1)
        matched["date"] = today_str
        if fix.strip():
            matched["fix"] = fix.strip()
        escalated = matched["count"] >= 3
        entry_id = matched["id"]
        new_row = (
            f"| {entry_id:02d} | {matched['date']} | {matched['type']} | "
            f"{matched['mistake']} | {matched['fix']} | {matched['count']}/3 |"
        )
        updated_lines = []
        for line in lines:
            m = ROW_RE.match(line.strip())
            if m and int(m.group(1)) == entry_id:
                updated_lines.append(new_row)
            else:
                updated_lines.append(line)
        mistakes_file.write_text("\n".join(updated_lines) + "\n", encoding="utf-8")
    else:
        next_id = max((r["id"] for r in existing), default=0) + 1
        new_row = (
            f"| {next_id:02d} | {today_str} | {mistake_type.strip()} | "
            f"{mistake.strip().replace('|', '/')} | {fix.strip().replace('|', '/')} | 1/3 |"
        )
        # Insert newest immediately after table separator row
        inserted = False
        updated_lines = []
        for line in lines:
            updated_lines.append(line)
            if not inserted and line.strip().startswith("|---"):
                updated_lines.append(new_row)
                inserted = True
        if not inserted:
            updated_lines.append(new_row)
        mistakes_file.write_text("\n".join(updated_lines) + "\n", encoding="utf-8")
        entry_id = next_id

    result = {
        "status": "ESCALATION_REQUIRED" if escalated else "RECORDED",
        "id": entry_id,
        "count": matched["count"] if matched else 1,
        "escalated": escalated,
    }
    if escalated:
        result["escalation_action"] = (
            f"Mistake #{entry_id:02d} reached 3/3 repetitions. Promote fix into "
            "`.agent/02-rules/` or add an automated check in `.agent/governance/`."
        )
    return result


def prune_stale_mistakes(
    *,
    root: Path = ROOT,
    max_age_days: int = 30,
    reference_date: date | None = None,
) -> dict:
    """Archive 1/3 mistakes older than max_age_days into mistakes-archive.md."""
    mistakes_file = root / MISTAKES_PATH
    archive_file = root / ARCHIVE_PATH
    if not mistakes_file.exists():
        return {"status": "SKIP", "archived": 0}

    ref = reference_date or date.today()
    lines = mistakes_file.read_text(encoding="utf-8").splitlines()
    kept_lines: list[str] = []
    archived_rows: list[dict] = []

    for line in lines:
        m = ROW_RE.match(line.strip())
        if m:
            row_date = date.fromisoformat(m.group(2))
            count = int(m.group(6))
            age = (ref - row_date).days
            if age > max_age_days and count == 1:
                archived_rows.append({
                    "id": int(m.group(1)),
                    "date": m.group(2),
                    "type": m.group(3).strip(),
                    "mistake": m.group(4).strip(),
                    "fix": m.group(5).strip(),
                    "age_days": age,
                })
                continue
        kept_lines.append(line)

    if archived_rows:
        mistakes_file.write_text("\n".join(kept_lines) + "\n", encoding="utf-8")
        if archive_file.exists():
            arch_lines = archive_file.read_text(encoding="utf-8").splitlines()
        else:
            arch_lines = [
                "# Mistakes Archive — Historical Mistakes",
                "| # | Date | Type | Mistake | Learned rule | Archive reason |",
                "|---|------|------|---------|--------------|----------------|",
            ]
        for row in archived_rows:
            arch_lines.append(
                f"| {row['id']:02d} | {row['date']} | {row['type']} | "
                f"{row['mistake']} | {row['fix']} | Auto-archived after {row['age_days']}d without repetition |"
            )
        archive_file.write_text("\n".join(arch_lines) + "\n", encoding="utf-8")

    return {"status": "PASS", "archived": len(archived_rows), "entries": archived_rows}


def create_checkpoint(
    *,
    summary: str,
    next_step: str,
    root: Path = ROOT,
) -> dict:
    """Persist a compact, merge-safe session checkpoint snapshot."""
    task_file = root / ".agent/task-contracts/current.json"
    evidence_file = root / ".agent/evidence/current.json"

    task = json.loads(task_file.read_text(encoding="utf-8")) if task_file.exists() else {}
    evidence = json.loads(evidence_file.read_text(encoding="utf-8")) if evidence_file.exists() else {}

    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    task_id = str(task.get("task_id") or "session")
    payload = {
        "schema_version": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "task_id": task_id,
        "classification": task.get("classification"),
        "summary": summary.strip(),
        "next_step": next_step.strip(),
        "verified_checks": [
            {"check": c.get("check"), "status": c.get("status")}
            for c in evidence.get("checks", [])
        ],
    }

    out_dir = root / CHECKPOINTS_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / f"{task_id}-{ts}.json"
    target.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"status": "PASS", "checkpoint": str(target.relative_to(root)), "payload": payload}


def main() -> int:
    parser = argparse.ArgumentParser(description="AOS Living Memory Manager")
    sub = parser.add_subparsers(dest="cmd", required=True)

    rec = sub.add_parser("record-mistake")
    rec.add_argument("--mistake", required=True)
    rec.add_argument("--fix", required=True)
    rec.add_argument("--type", dest="mistake_type", default="[Type B]")

    prune = sub.add_parser("prune-mistakes")
    prune.add_argument("--max-age-days", type=int, default=30)

    cp = sub.add_parser("checkpoint")
    cp.add_argument("--summary", required=True)
    cp.add_argument("--next", dest="next_step", required=True)

    args = parser.parse_args()
    if args.cmd == "record-mistake":
        res = record_mistake(mistake=args.mistake, fix=args.fix, mistake_type=args.mistake_type)
    elif args.cmd == "prune-mistakes":
        res = prune_stale_mistakes(max_age_days=args.max_age_days)
    else:
        res = create_checkpoint(summary=args.summary, next_step=args.next_step)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
