---
description: Install the pragmatist status line (model | folder | branch | ctx % | cost) into your user settings
---

A plugin cannot set `statusLine`, and the plugin's own folder changes on every update, so the script is copied
to a stable path first.

1. Check `~/.claude/settings.json`. If it already has a `statusLine`, show it and ask whether to replace it. Stop on no.
2. Copy `statusline/statusline.py` from this plugin's root (the directory above this command's `commands/` folder;
   in a hook it is `$CLAUDE_PLUGIN_ROOT`) to `~/.claude/pragmatist-statusline.py`.
3. Show the exact change and ask for OK, then set in `~/.claude/settings.json` (keep every other key):
   `"statusLine": {"type": "command", "command": "python3 ~/.claude/pragmatist-statusline.py"}`
4. Tell the user in one line: the status line shows in the terminal CLI (not in the desktop app), and to run
   `/pragmatist:statusline` again after a plugin update to refresh the copy.
