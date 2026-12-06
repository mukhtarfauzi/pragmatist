#!/usr/bin/env python3
"""Merge / unmerge claude-harness settings into a user's Claude Code settings.json.

Usage:
  merge_settings.py install   <settings.json> <harness.settings.json> <manifest.json> <harness_dir>
  merge_settings.py uninstall <settings.json> <manifest.json>

Rules (install):
  - permissions.allow/ask/deny: union; only entries the user did not already have are recorded.
  - hooks: harness entries are appended per event unless an identical command exists.
  - statusLine: set only if the user has none.
  - Existing settings are backed up to <settings.json>.bak-<timestamp> before writing.
"""
import json
import os
import shutil
import sys
import time

MARK = "/hooks/"  # harness hook commands contain the harness dir + this


def load(path, default):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        text = f.read().strip()
    return json.loads(text) if text else default


def save(path, data):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, path)


def backup(path):
    if os.path.exists(path):
        dst = f"{path}.bak-{time.strftime('%Y%m%d-%H%M%S')}"
        shutil.copy2(path, dst)
        return dst
    return None


def hook_commands(entry):
    return [h.get("command", "") for h in entry.get("hooks", [])]


def install(settings_path, harness_path, manifest_path, harness_dir):
    with open(harness_path, encoding="utf-8") as f:
        raw = f.read().replace("{{HARNESS}}", harness_dir)
    harness = json.loads(raw)
    settings = load(settings_path, {})
    old_manifest = load(manifest_path, {})
    manifest = {"permissions": {}, "hooks": [], "statusLine": old_manifest.get("statusLine", False)}

    # permissions
    perms = settings.setdefault("permissions", {})
    for kind, items in harness.get("permissions", {}).items():
        current = perms.setdefault(kind, [])
        previously_ours = set(old_manifest.get("permissions", {}).get(kind, []))
        added = []
        for item in items:
            if item not in current:
                current.append(item)
                added.append(item)
            elif item in previously_ours:
                added.append(item)  # keep ownership across re-installs
        manifest["permissions"][kind] = added

    # hooks
    hooks = settings.setdefault("hooks", {})
    for event, entries in harness.get("hooks", {}).items():
        current = hooks.setdefault(event, [])
        existing_cmds = {c for e in current for c in hook_commands(e)}
        for entry in entries:
            cmds = hook_commands(entry)
            if all(c in existing_cmds for c in cmds):
                continue
            current.append(entry)
        for entry in entries:
            for c in hook_commands(entry):
                manifest["hooks"].append(c)

    # statusLine
    if "statusLine" in harness:
        if "statusLine" not in settings:
            settings["statusLine"] = harness["statusLine"]
            manifest["statusLine"] = True
        elif manifest["statusLine"]:
            settings["statusLine"] = harness["statusLine"]  # ours: refresh path

    bak = backup(settings_path)
    save(settings_path, settings)
    save(manifest_path, manifest)
    print(f"  settings merged -> {settings_path}" + (f" (backup: {bak})" if bak else ""))
    if not manifest["statusLine"]:
        print("  statusLine: kept your existing one (harness statusline not installed)")


def uninstall(settings_path, manifest_path):
    settings = load(settings_path, None)
    manifest = load(manifest_path, None)
    if settings is None or manifest is None:
        print("  nothing to unmerge")
        return
    perms = settings.get("permissions", {})
    for kind, items in manifest.get("permissions", {}).items():
        if kind in perms:
            perms[kind] = [p for p in perms[kind] if p not in items]
            if not perms[kind]:
                del perms[kind]
    if "permissions" in settings and not settings["permissions"]:
        del settings["permissions"]

    ours = set(manifest.get("hooks", []))
    hooks = settings.get("hooks", {})
    for event in list(hooks):
        kept = []
        for entry in hooks[event]:
            remaining = [h for h in entry.get("hooks", []) if h.get("command") not in ours]
            if remaining:
                entry["hooks"] = remaining
                kept.append(entry)
        if kept:
            hooks[event] = kept
        else:
            del hooks[event]
    if "hooks" in settings and not settings["hooks"]:
        del settings["hooks"]

    if manifest.get("statusLine") and "statusLine" in settings:
        del settings["statusLine"]

    bak = backup(settings_path)
    save(settings_path, settings)
    os.remove(manifest_path)
    print(f"  settings unmerged -> {settings_path} (backup: {bak})")


if __name__ == "__main__":
    if len(sys.argv) >= 6 and sys.argv[1] == "install":
        install(*sys.argv[2:6])
    elif len(sys.argv) >= 4 and sys.argv[1] == "uninstall":
        uninstall(*sys.argv[2:4])
    else:
        print(__doc__)
        sys.exit(1)
