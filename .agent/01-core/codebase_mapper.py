"""AOS v9.0 Automatic Codebase Mapper.

Deterministically scans a repository (ignoring node_modules, .git, dist, build,
__pycache__, venv) to produce a compact structural map + sensitive-path inventory
for `.agent/04-memory/codebase-map.md`, preventing manual Init Fossilization.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(".")
IGNORED_DIRS = {
    ".git",
    "node_modules",
    "dist",
    "build",
    "out",
    ".next",
    ".nuxt",
    "__pycache__",
    ".venv",
    "venv",
    "target",
    "bin",
    "obj",
    "coverage",
    ".pytest_cache",
    ".mypy_cache",
}

SENSITIVE_HINTS = ("auth", "security", "migration", "prisma", "drizzle", ".github/workflows", "docker", "terraform", "k8s")


def scan_codebase(root: Path = ROOT, *, max_depth: int = 2) -> dict:
    root = root.resolve()
    top_dirs: dict[str, int] = {}
    extensions: dict[str, int] = {}
    sensitive_areas: list[str] = []
    manifests: list[str] = []

    manifest_names = {
        "package.json",
        "pyproject.toml",
        "requirements.txt",
        "go.mod",
        "Cargo.toml",
        "pom.xml",
        "build.gradle",
        "build.gradle.kts",
        "pubspec.yaml",
        "Dockerfile",
        "docker-compose.yml",
    }

    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if any(part in IGNORED_DIRS for part in rel.parts):
            continue
        if len(rel.parts) > max_depth + 2:
            continue
        rel_posix = rel.as_posix()
        if path.is_file():
            top = rel.parts[0] if len(rel.parts) > 1 else "."
            top_dirs[top] = top_dirs.get(top, 0) + 1
            ext = path.suffix.lower() or path.name.lower()
            extensions[ext] = extensions.get(ext, 0) + 1
            if path.name in manifest_names or path.suffix.lower() in {".csproj", ".sln"}:
                manifests.append(rel_posix)
        elif path.is_dir() and len(rel.parts) <= max_depth:
            lower = rel_posix.lower()
            if any(hint in lower for hint in SENSITIVE_HINTS):
                sensitive_areas.append(rel_posix)

    return {
        "root": root.name,
        "manifests": sorted(set(manifests)),
        "top_directories": dict(sorted(top_dirs.items())),
        "top_extensions": dict(
            sorted(extensions.items(), key=lambda kv: (-kv[1], kv[0]))[:10]
        ),
        "sensitive_areas": sorted(set(sensitive_areas)),
    }


def render_codebase_map_markdown(scan: dict) -> str:
    lines = [
        "# Codebase Map (Auto-Indexed by AOS v9.0)",
        "",
        "> Loaded on demand only. Regenerate anytime with `python .agent/aos.py map --write`.",
        "",
        "## Detected Manifests",
    ]
    if scan["manifests"]:
        for m in scan["manifests"]:
            lines.append(f"- `{m}`")
    else:
        lines.append("- None detected")

    lines.append("")
    lines.append("## Module Footprint (Top-Level)")
    for folder, count in scan["top_directories"].items():
        lines.append(f"- `{folder}/` — {count} file(s)")

    lines.append("")
    lines.append("## Sensitive & High-Risk Areas")
    if scan["sensitive_areas"]:
        for area in scan["sensitive_areas"]:
            lines.append(f"- `{area}`")
    else:
        lines.append("- None auto-detected")

    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Auto-index codebase structure for AOS")
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--write", action="store_true", help="Write .agent/04-memory/codebase-map.md")
    args = parser.parse_args()

    target_root = Path(args.root)
    scan = scan_codebase(target_root)
    if args.write:
        out = target_root / ".agent/04-memory/codebase-map.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render_codebase_map_markdown(scan), encoding="utf-8")
        print(json.dumps({"status": "PASS", "written": str(out), "scan": scan}, indent=2))
        return 0
    print(json.dumps({"status": "PASS", "scan": scan}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
