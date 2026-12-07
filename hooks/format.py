#!/usr/bin/env python3
"""PostToolUse hook: format the file Claude just edited, using the project's own tools.

Runs only formatters that are already installed (never downloads anything) and
never blocks Claude: any failure is ignored. Opt out per project by creating
`.claude/no-format`, or globally with PRAGMATIST_FORMAT=0 (or the older HARNESS_FORMAT=0).
"""
import json
import os
import shutil
import subprocess
import sys


def find_up(start, name):
    d = os.path.abspath(start)
    while True:
        if os.path.exists(os.path.join(d, name)):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent


def run(cmd, cwd):
    try:
        subprocess.run(cmd, cwd=cwd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
    except Exception:
        pass


def main():
    if "0" in (os.environ.get("PRAGMATIST_FORMAT"), os.environ.get("HARNESS_FORMAT")):
        return
    try:
        data = json.load(sys.stdin)
    except Exception:
        return
    tool_input = data.get("tool_input") or {}
    path = tool_input.get("file_path") or tool_input.get("path")
    if not path or not os.path.isfile(path):
        return
    cwd = data.get("cwd") or os.path.dirname(path)
    project = find_up(os.path.dirname(path), ".git") or cwd
    if os.path.exists(os.path.join(project, ".claude", "no-format")):
        return

    ext = os.path.splitext(path)[1].lower()
    which = shutil.which

    if ext == ".go":
        if which("goimports"):
            run(["goimports", "-w", path], project)
        elif which("gofmt"):
            run(["gofmt", "-w", path], project)
    elif ext == ".swift":
        if which("swiftformat"):
            run(["swiftformat", "--quiet", path], project)
        elif which("swift-format"):
            run(["swift-format", "format", "--in-place", path], project)
    elif ext == ".dart":
        if which("dart"):
            run(["dart", "format", path], project)
    elif ext == ".rs":
        if which("rustfmt"):
            run(["rustfmt", "--edition", "2021", path], project)
    elif ext in {".ts", ".js", ".mjs", ".cjs", ".svelte", ".css", ".scss", ".html", ".json"}:
        # only the project's local prettier, never npx (no network, no surprise installs)
        root = find_up(os.path.dirname(path), "package.json")
        if root:
            prettier = os.path.join(root, "node_modules", ".bin", "prettier")
            if os.path.exists(prettier):
                run([prettier, "--write", "--log-level", "silent", path], root)


if __name__ == "__main__":
    main()
    sys.exit(0)
