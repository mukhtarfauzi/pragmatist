#!/usr/bin/env python3
"""PreToolUse hook (Bash): block clearly destructive commands, ask for risky ones.

Exit code 2 blocks the command and shows the reason to Claude.
A JSON "ask" decision makes Claude Code ask you before running it.
"""
import json
import re
import sys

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


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    cmd = (data.get("tool_input") or {}).get("command", "")
    if not cmd:
        return 0
    for pattern, reason in BLOCK:
        if re.search(pattern, cmd, re.IGNORECASE):
            print(f"[harness guard] {reason}", file=sys.stderr)
            return 2
    for pattern, reason in ASK:
        if re.search(pattern, cmd, re.IGNORECASE):
            print(json.dumps({
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "ask",
                    "permissionDecisionReason": f"[harness guard] {reason}",
                }
            }))
            return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
