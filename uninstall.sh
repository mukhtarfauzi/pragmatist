#!/usr/bin/env bash
# Removes everything install.sh added. Your own files and settings stay.
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CLAUDE_DIR="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
HARNESS_LINK="$CLAUDE_DIR/harness"

for dir in commands agents skills; do
  [ -d "$CLAUDE_DIR/$dir" ] || continue
  for item in "$CLAUDE_DIR/$dir"/*; do
    [ -L "$item" ] || continue
    target="$(readlink "$item")"
    case "$target" in "$REPO"/*) rm "$item" ;; esac
  done
done

IMPORT_LINE="@$HARNESS_LINK/global/CLAUDE.md"
if [ -f "$CLAUDE_DIR/CLAUDE.md" ]; then
  grep -vxF "$IMPORT_LINE" "$CLAUDE_DIR/CLAUDE.md" > "$CLAUDE_DIR/CLAUDE.md.tmp" || true
  mv "$CLAUDE_DIR/CLAUDE.md.tmp" "$CLAUDE_DIR/CLAUDE.md"
fi

python3 "$REPO/lib/merge_settings.py" uninstall "$CLAUDE_DIR/settings.json" "$CLAUDE_DIR/.harness-manifest.json"

[ -L "$HARNESS_LINK" ] && rm "$HARNESS_LINK"
echo "claude-harness removed."
