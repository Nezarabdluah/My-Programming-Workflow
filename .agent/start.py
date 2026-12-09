"""AOS Quick Start — prints or copies the canonical boot prompt cross-platform.

Usage:
  python .agent/start.py          -> prints boot prompt to screen
  python .agent/start.py --copy   -> copies to clipboard (Windows / macOS / Linux)
  python .agent/start.py --check  -> runs full governance + mutation verification
"""

from __future__ import annotations

import platform
import shutil
import subprocess
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def copy_to_clipboard(text: str) -> tuple[bool, str]:
    system = platform.system().lower()
    if system == "windows":
        if shutil.which("clip"):
            proc = subprocess.Popen(["clip"], stdin=subprocess.PIPE)
            proc.communicate(text.encode("utf-16le"))
            return proc.returncode == 0, "clip"
    elif system == "darwin":
        if shutil.which("pbcopy"):
            proc = subprocess.Popen(["pbcopy"], stdin=subprocess.PIPE)
            proc.communicate(text.encode("utf-8"))
            return proc.returncode == 0, "pbcopy"
    else:
        for cmd in (["wl-copy"], ["xclip", "-selection", "clipboard"], ["xsel", "--clipboard", "--input"]):
            if shutil.which(cmd[0]):
                proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
                proc.communicate(text.encode("utf-8"))
                return proc.returncode == 0, cmd[0]
    return False, "no clipboard utility found"


def build_boot_prompt(root: Path) -> str:
    agent_dir = root / ".agent"
    boot_files = [
        agent_dir / "01-core" / "boot-manifest.md",
        agent_dir / "04-memory" / "project-context.md",
        agent_dir / "04-memory" / "learned-mistakes.md",
        agent_dir / "04-memory" / "active-tasks.md",
        agent_dir / "VERSION",
    ]
    parts = [
        "# AOS — Agent Operating System (Auto-loaded Boot Prompt)\n",
        "> Follow these instructions exactly. They are your operating contract.\n",
    ]
    for path in boot_files:
        if path.exists():
            content = path.read_text(encoding="utf-8").strip()
            rel = path.relative_to(root).as_posix()
            parts.append(f"\n---\n## File: {rel}\n\n{content}\n")
        else:
            parts.append(f"\n> Missing: {path.relative_to(root).as_posix()}\n")

    parts.append("\n---\n## Quick Reference\n")
    parts.append("- Unified CLI: `python .agent/aos.py <gate|hydrate|diff-check|check|sync|map|doctor|verify|mcp>`")
    parts.append("- Execution Gate: `python .agent/01-core/execution_gate.py`")
    parts.append("- Evidence: `python .agent/01-core/evidence_recorder.py --check <name>`")
    parts.append("- Full verification: `python .agent/governance/verify.py`")
    parts.append("- Context map: `.agent/01-core/context-map.json`\n")
    return "\n".join(parts)


def main() -> int:
    root = Path(__file__).parent.parent
    agent_dir = root / ".agent"

    if "--check" in sys.argv:
        completed = subprocess.run(
            [sys.executable, str(agent_dir / "governance" / "verify.py")],
            cwd=str(root),
            check=False,
        )
        return completed.returncode

    full_prompt = build_boot_prompt(root)

    if "--copy" in sys.argv:
        ok, tool = copy_to_clipboard(full_prompt)
        if ok:
            print(f"Boot prompt copied to clipboard via {tool}! ({len(full_prompt)} chars)")
            print("Paste it into your AI chat to start working with AOS.")
            return 0
        print(f"Clipboard unavailable ({tool}); printing prompt instead:\n")
        print(full_prompt)
        return 0

    print(full_prompt)
    print(f"\n{'=' * 60}")
    print(f"{len(full_prompt)} chars | Tip: use --copy (Windows/macOS/Linux) or --check")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
