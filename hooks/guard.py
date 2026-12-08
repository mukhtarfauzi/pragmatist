#!/usr/bin/env python3
"""PreToolUse hook (Bash, Read, Skill): block clearly destructive commands and secret reads, ask for
risky ones, and in perfectionist projects deny workflow skills a perfectionist stage replaces.

Exit code 2 blocks the call and shows the reason to Claude.
A JSON "ask" decision makes Claude Code ask you before running it.
A plugin cannot ship permission rules, so this hook also stands in for the Read deny rules.
"""
import json
import os
import re
import sys

# file names the Read tool must not open (templates such as .env.example stay readable)
SECRET_FILE = re.compile(
    r"^\.env(\.(?!(example|sample|template)$)[\w.-]+)?$|\.(pem|p12|keystore|jks)$|^key\.properties$",
    re.IGNORECASE,
)

BLOCK = [
    (r"\brm\s+(-[a-zA-Z]*r[a-zA-Z]*f|-[a-zA-Z]*f[a-zA-Z]*r)\b[^;&|]*\s(/|~|\$HOME|/\*|~/\*)(\s|$)",
     "Refusing rm -rf on / or home directory."),
    (r"\bgit\s+push\b[^;&|]*\s(--force(?!-with-lease)|-f)\b[^;&|]*\b(main|master|develop|release[/\w-]*)\b",
     "Force-push to a protected branch is blocked."),
    (r"\b(cat|less|more|head|tail|bat)\b[^;&|]*(\.env(?!\.(example|sample|template))\b|\.pem\b|\.p12\b|\.jks\b|\.keystore\b|key\.properties)",
     "Reading secret files is blocked."),
    (r"\b(mkfs|dd\s+if=)", "Disk-level command blocked."),
    (r"\bDROP\s+(DATABASE|SCHEMA)\b", "DROP DATABASE/SCHEMA blocked; run it yourself if intended."),
]

ASK = [
    (r"\bgit\s+reset\s+--hard\b", "git reset --hard discards local changes."),
    (r"\bgit\s+clean\s+-[a-zA-Z]*f", "git clean -f deletes untracked files."),
    (r"\bgit\s+push\b[^;&|]*(--force|-f)\b", "Force-push rewrites remote history."),
    (r"\bgit\s+(checkout|restore)\s+(--\s+)?\.\s*$", "This discards all unstaged changes."),
    (r"\bDROP\s+TABLE\b|\bTRUNCATE\b", "Destructive SQL."),
    (r"\b(flutter|dart)\s+pub\s+(add|upgrade)\b|\bgo\s+get\b|\b(npm|pnpm)\s+(i|install|add)\s+\S", "Adds or upgrades a dependency."),
]


# Superpowers workflow skills and the perfectionist stage that replaces each one. A skill is denied
# only once its replacement has shipped: each perfectionist stage adds its entry when it ships.
#   "brainstorming": "perfectionist-think"                    (perfectionist sub-project 2) — shipped in perfectionist 0.2.0
#   "writing-plans": "perfectionist-plan"                     (sub-project 3) — shipped in perfectionist 0.2.0
#   "executing-plans": "perfectionist-build"                  (sub-project 4) — shipped in perfectionist 0.3.0
#   "subagent-driven-development": "perfectionist-build"      (sub-project 4) — shipped in perfectionist 0.3.0
#   "finishing-a-development-branch": "perfectionist-finish"  (sub-project 5)
REPLACED_SKILLS = {
    "brainstorming": "perfectionist-think",
    "writing-plans": "perfectionist-plan",
    "executing-plans": "perfectionist-build",
    "subagent-driven-development": "perfectionist-build",
}


def perfectionist_enabled(cwd):
    """True when the nearest docs/features/README.md up from cwd has a `perfectionist:` key."""
    d = os.path.abspath(cwd or ".")
    while True:
        readme = os.path.join(d, "docs", "features", "README.md")
        if os.path.isfile(readme):
            try:
                with open(readme, encoding="utf-8", errors="replace") as fh:
                    head = fh.read(4096)
            except OSError:
                return False
            block = re.match(r"^---\s*\n(.*?)\n---", head, re.S)
            return bool(block and re.search(r"^perfectionist:\s*\S", block.group(1), re.M))
        parent = os.path.dirname(d)
        if parent == d:
            return False
        d = parent


def skill_decision(data, replaced):
    """Deny payload for a replaced workflow skill in a perfectionist project, else None."""
    name = str((data.get("tool_input") or {}).get("skill", "")).split(":")[-1]
    replacement = replaced.get(name)
    if not replacement or not perfectionist_enabled(data.get("cwd")):
        return None
    return {"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": (
            f"[pragmatist guard] This project keeps perfectionist feature docs: "
            f"use the {replacement} skill instead of {name}. If that skill is not available, "
            f"update perfectionist to its latest version, or type /{name} yourself."
        ),
    }}


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    tool_input = data.get("tool_input") or {}
    if data.get("tool_name") == "Skill":
        decision = skill_decision(data, REPLACED_SKILLS)
        if decision:
            print(json.dumps(decision))
        return 0
    if data.get("tool_name") == "Read":
        name = os.path.basename(tool_input.get("file_path", ""))
        if SECRET_FILE.search(name):
            print("[pragmatist guard] Reading secret files is blocked.", file=sys.stderr)
            return 2
        return 0
    cmd = tool_input.get("command", "")
    if not cmd:
        return 0
    for pattern, reason in BLOCK:
        if re.search(pattern, cmd, re.IGNORECASE):
            print(f"[pragmatist guard] {reason}", file=sys.stderr)
            return 2
    for pattern, reason in ASK:
        if re.search(pattern, cmd, re.IGNORECASE):
            print(json.dumps({
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "ask",
                    "permissionDecisionReason": f"[pragmatist guard] {reason}",
                }
            }))
            return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
