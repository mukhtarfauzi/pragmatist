#!/usr/bin/env python3
"""SessionStart hook: inject a tiny, high-value context line (stdout goes to Claude).

Kept deliberately short (a few lines) because it is paid for on every session.
"""
import glob
import json
import os
import re
import subprocess
import sys


def git(args, cwd):
    try:
        out = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=3)
        return out.stdout.strip() if out.returncode == 0 else ""
    except Exception:
        return ""


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        data = {}
    cwd = data.get("cwd") or os.getcwd()
    lines = []

    branch = git(["rev-parse", "--abbrev-ref", "HEAD"], cwd)
    if branch:
        dirty = git(["status", "--porcelain"], cwd)
        n = len(dirty.splitlines()) if dirty else 0
        lines.append(f"git: branch {branch}, {n} changed file(s)")

    root = git(["rev-parse", "--show-toplevel"], cwd) or cwd
    handoff = os.path.join(root, ".claude", "handoff.md")
    if os.path.isfile(handoff):
        lines.append("A handoff from a previous session exists at .claude/handoff.md; offer /pickup if the user's task matches.")

    status_files = glob.glob(os.path.join(root, ".claude", "orchestra", "status", "*.md"))
    if status_files:
        states = {}
        for p in status_files:
            try:
                with open(p, encoding="utf-8") as f:
                    m = re.search(r"^state:\s*(\S+)", f.read(), re.MULTILINE)
                s = m.group(1) if m else "unknown"
            except Exception:
                s = "unknown"
            states[s] = states.get(s, 0) + 1
        summary = ", ".join(f"{v} {k}" for k, v in sorted(states.items()))
        lines.append(f"orchestra: {len(status_files)} worker task(s) ({summary}); /board shows details.")

    if not os.path.isfile(os.path.join(root, "CLAUDE.md")) and branch:
        lines.append("No project CLAUDE.md yet; suggest /setup-project once.")

    if lines:
        print("[harness] " + " | ".join(lines))


if __name__ == "__main__":
    main()
    sys.exit(0)
