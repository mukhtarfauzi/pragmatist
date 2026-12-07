#!/usr/bin/env python3
"""SessionStart hook: inject the pragmatist working rules plus one status line (stdout goes to Claude).

The rules (rules/core.md) replace a global CLAUDE.md, which a plugin cannot ship. They are
skipped on `resume` (already in the transcript) and can be turned off with PRAGMATIST_RULES=0 (or the older HARNESS_RULES=0).
Everything here is paid for on every session, so keep it short.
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

    if data.get("source") != "resume" and "0" not in (os.environ.get("PRAGMATIST_RULES"), os.environ.get("HARNESS_RULES")):
        rules = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rules", "core.md")
        try:
            with open(rules, encoding="utf-8") as f:
                print(f.read().strip() + "\n")
        except OSError:
            pass

    branch = git(["rev-parse", "--abbrev-ref", "HEAD"], cwd)
    if branch:
        dirty = git(["status", "--porcelain"], cwd)
        n = len(dirty.splitlines()) if dirty else 0
        lines.append(f"git: branch {branch}, {n} changed file(s)")

    root = git(["rev-parse", "--show-toplevel"], cwd) or cwd
    handoff = os.path.join(root, ".claude", "handoff.md")
    if os.path.isfile(handoff):
        lines.append("A handoff from a previous session exists at .claude/handoff.md; offer /pragmatist:pickup if the user's task matches.")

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
        lines.append(f"orchestra: {len(status_files)} worker task(s) ({summary}); /pragmatist:board shows details.")

    has_rules = any(os.path.isfile(os.path.join(root, *p)) for p in (("CLAUDE.md",), (".claude", "CLAUDE.md"), ("AGENTS.md",)))
    if not has_rules and branch:
        lines.append("No project CLAUDE.md yet; suggest /pragmatist:setup-project once.")

    if lines:
        print("[pragmatist] " + " | ".join(lines))


if __name__ == "__main__":
    main()
    sys.exit(0)
