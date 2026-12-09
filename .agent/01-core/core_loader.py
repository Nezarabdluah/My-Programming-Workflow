"""AOS v9.0 Shared Core Loader & Worktree-Aware Contract Resolution.

Eliminates duplicated importlib boilerplate across core modules and provides
branch/worktree-safe task contract & evidence path resolution while remaining
100% backward-compatible with `.agent/task-contracts/current.json`.
"""

from __future__ import annotations

import importlib.util
import json
import os
import re
import subprocess
from pathlib import Path
from typing import Any

CORE_DIR = Path(__file__).resolve().parent
AGENT_DIR = CORE_DIR.parent
ROOT_DIR = AGENT_DIR.parent

_MODULE_CACHE: dict[tuple[str, str], Any] = {}


def load_core_module(name: str, filename: str | None = None):
    """Load a sibling Python module from `.agent/01-core/` with caching."""
    target = CORE_DIR / (filename or f"{name}.py")
    key = (name, str(target.resolve()))
    if key in _MODULE_CACHE:
        return _MODULE_CACHE[key]
    if not target.exists():
        raise FileNotFoundError(f"Missing AOS core module: {target}")
    spec = importlib.util.spec_from_file_location(f"aos_core_{name}", target)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not create module spec for {target}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    _MODULE_CACHE[key] = module
    return module


def load_json_file(path: Path, error_cls: type[Exception] = ValueError) -> dict:
    if not path.exists():
        raise error_cls(f"Missing required JSON file: {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise error_cls(f"Invalid JSON in {path}: {exc}") from exc


def current_git_branch(root: Path = Path(".")) -> str | None:
    try:
        proc = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if proc.returncode == 0:
            branch = proc.stdout.strip()
            if branch and branch != "HEAD":
                return branch
    except Exception:
        pass
    return None


def current_git_head(root: Path = Path(".")) -> str | None:
    try:
        proc = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            return proc.stdout.strip()
    except Exception:
        pass
    return None


def safe_branch_slug(branch: str) -> str:
    return re.sub(r"[^a-zA-Z0-9._-]+", "-", branch).strip("-") or "default"


def resolve_task_contract_path(root: Path = Path(".")) -> Path:
    """Resolve active task contract path (supports AOS_TASK_CONTRACT / branch-scoped)."""
    env_override = os.environ.get("AOS_TASK_CONTRACT")
    if env_override:
        return Path(env_override)
    branch = current_git_branch(root)
    if branch and branch not in {"main", "master"}:
        scoped = root / ".agent/task-contracts/branches" / f"{safe_branch_slug(branch)}.json"
        if scoped.exists():
            return scoped
    return root / ".agent/task-contracts/current.json"


def resolve_evidence_path(root: Path = Path(".")) -> Path:
    """Resolve active evidence bundle path (supports AOS_EVIDENCE_PATH / branch-scoped)."""
    env_override = os.environ.get("AOS_EVIDENCE_PATH")
    if env_override:
        return Path(env_override)
    branch = current_git_branch(root)
    if branch and branch not in {"main", "master"}:
        scoped_task = root / ".agent/task-contracts/branches" / f"{safe_branch_slug(branch)}.json"
        if scoped_task.exists():
            return root / ".agent/evidence/branches" / f"{safe_branch_slug(branch)}.json"
    return root / ".agent/evidence/current.json"
