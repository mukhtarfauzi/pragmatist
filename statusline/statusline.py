#!/usr/bin/env python3
"""Status line: model | folder | git branch | context used | session cost.

Context % comes from the status-line JSON when Claude Code provides it; otherwise
it is estimated from the last assistant turn's token usage in the transcript.
Colors: green < 50%, yellow < 75%, red >= 75% (time to /pragmatist:handoff + /clear or /compact).
"""
import json
import os
import subprocess
import sys

GREEN, YELLOW, RED, DIM, RESET = "\033[32m", "\033[33m", "\033[31m", "\033[2m", "\033[0m"


def branch(cwd):
    try:
        out = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=cwd,
                             capture_output=True, text=True, timeout=1)
        return out.stdout.strip() if out.returncode == 0 else ""
    except Exception:
        return ""


def context_from_payload(data):
    cw = data.get("context_window") or {}
    for key in ("used_percentage", "used_percent", "percentage"):
        if isinstance(cw.get(key), (int, float)):
            return float(cw[key])
    used, size = cw.get("total_input_tokens"), cw.get("context_window_size")
    if isinstance(used, (int, float)) and isinstance(size, (int, float)) and size:
        return 100.0 * used / size
    return None


def context_from_transcript(path, model_id):
    if not path or not os.path.isfile(path):
        return None
    try:
        with open(path, "rb") as f:
            f.seek(0, os.SEEK_END)
            size = f.tell()
            f.seek(max(0, size - 400_000))
            tail = f.read().decode("utf-8", "ignore").splitlines()
    except Exception:
        return None
    for line in reversed(tail):
        try:
            rec = json.loads(line)
        except Exception:
            continue
        usage = (rec.get("message") or {}).get("usage")
        if rec.get("type") == "assistant" and usage:
            used = sum(usage.get(k, 0) or 0 for k in
                       ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
            window = 1_000_000 if "1m" in (model_id or "").lower() else 200_000
            return 100.0 * used / window
    return None


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        data = {}
    model = (data.get("model") or {}).get("display_name") or "Claude"
    model_id = (data.get("model") or {}).get("id", "")
    cwd = (data.get("workspace") or {}).get("current_dir") or data.get("cwd") or os.getcwd()
    parts = [model, os.path.basename(cwd.rstrip("/")) or cwd]

    b = branch(cwd)
    if b:
        parts.append(f"⎇ {b}")

    pct = context_from_payload(data)
    if pct is None:
        pct = context_from_transcript(data.get("transcript_path"), model_id)
    if pct is not None:
        color = GREEN if pct < 50 else YELLOW if pct < 75 else RED
        parts.append(f"{color}ctx {pct:.0f}%{RESET}")

    cost = (data.get("cost") or {}).get("total_cost_usd")
    if isinstance(cost, (int, float)):
        parts.append(f"{DIM}${cost:.2f}{RESET}")

    print(f" {DIM}|{RESET} ".join(parts))


if __name__ == "__main__":
    main()
