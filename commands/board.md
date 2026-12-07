---
description: Parent session - compact progress board from worker status files (never reads transcripts)
argument-hint: "[T<n> to focus, or 'answer T<n> <message>']"
---

You are the PARENT session. Args: $ARGUMENTS

- If args start with `answer T<n>`: append the rest, with a timestamp, to `.claude/orchestra/inbox/T<n>.md`. Confirm in one line and stop.
- Otherwise read `.claude/orchestra/board.md` and every `.claude/orchestra/status/*.md`. Read nothing else; no transcripts, no full diffs.
  For a single focused task you may add `git diff --stat <its branch>`.

Output:
1. A table: task | state | summary | updated | blockers (yes/no).
2. Each open question from workers, quoted in one line, with your proposed answer. Ask the user to confirm before sending it via `answer`.
3. Next actions: tasks whose dependencies are now done and can be spawned (`hs-spawn`), and tasks ready for /pragmatist:integrate.

Keep the whole reply under ~25 lines. Flag a status whose `updated:` is old relative to the others as possibly stalled.
