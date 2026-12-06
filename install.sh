#!/usr/bin/env bash
# claude-harness installer: links the harness into your user-level Claude Code config
# so it applies to every project. Safe to re-run (idempotent).
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CLAUDE_DIR="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
HARNESS_LINK="$CLAUDE_DIR/harness"

command -v python3 >/dev/null || { echo "python3 is required (xcode-select --install on macOS)"; exit 1; }

echo "claude-harness -> $CLAUDE_DIR"
mkdir -p "$CLAUDE_DIR"/{commands,agents,skills}

# 1) stable path to the repo
ln -sfn "$REPO" "$HARNESS_LINK"
echo "  linked $HARNESS_LINK -> $REPO"

# 2) commands, agents, skills (never overwrite a real file of yours)
link_item() {
  local src="$1" dst="$2"
  if [ -e "$dst" ] && [ ! -L "$dst" ]; then
    echo "  SKIP $dst (exists and is not a harness link)"
    return
  fi
  ln -sfn "$src" "$dst"
}
for f in "$REPO"/commands/*.md; do link_item "$f" "$CLAUDE_DIR/commands/$(basename "$f")"; done
for f in "$REPO"/agents/*.md;   do link_item "$f" "$CLAUDE_DIR/agents/$(basename "$f")"; done
for d in "$REPO"/skills/*/;     do d="${d%/}"; link_item "$d" "$CLAUDE_DIR/skills/$(basename "$d")"; done
echo "  linked commands, agents, skills"

# 3) global CLAUDE.md: import the harness rules (keeps your own content)
IMPORT_LINE="@$HARNESS_LINK/global/CLAUDE.md"
touch "$CLAUDE_DIR/CLAUDE.md"
if ! grep -qxF "$IMPORT_LINE" "$CLAUDE_DIR/CLAUDE.md"; then
  printf '%s\n\n%s\n' "$IMPORT_LINE" "$(cat "$CLAUDE_DIR/CLAUDE.md")" > "$CLAUDE_DIR/CLAUDE.md.tmp"
  mv "$CLAUDE_DIR/CLAUDE.md.tmp" "$CLAUDE_DIR/CLAUDE.md"
  echo "  added import to $CLAUDE_DIR/CLAUDE.md"
fi

# 4) settings.json: merge permissions, hooks, statusline (backup first)
python3 "$REPO/lib/merge_settings.py" install \
  "$CLAUDE_DIR/settings.json" "$REPO/settings/harness.settings.json" \
  "$CLAUDE_DIR/.harness-manifest.json" "$HARNESS_LINK"

chmod +x "$REPO"/bin/* "$REPO"/hooks/*.py "$REPO"/statusline/*.py 2>/dev/null || true

echo
echo "Done. Restart Claude Code, then in any project run: /setup-project"
echo "Optional: add $REPO/bin to PATH for hs-spawn (parallel worker sessions)."
