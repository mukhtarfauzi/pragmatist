---
description: Continue work from .claude/handoff.md in a fresh, small context
---

1. Read `.claude/handoff.md` (repo root). If it does not exist, say so and stop.
2. Run `git status --short` and `git diff --stat` only. Do not open files yet.
3. If the branch differs from the handoff or files changed since `updated:`, mention it in one line.
4. Reply with at most 5 lines: the goal, and the next step you are about to take. Then start it,
   opening only the files that step needs.
5. When this task is finished, delete `.claude/handoff.md` (or overwrite it via /pragmatist:handoff if work continues).
