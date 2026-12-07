---
description: Save the current task state to .claude/handoff.md so you can /clear and continue cheaply with /pragmatist:pickup
argument-hint: "[optional focus for the next session]"
---

Write `.claude/handoff.md` at the repo root (overwrite). Next-session focus from the user: $ARGUMENTS

Rules: max 40 lines, facts only, no narrative of what you tried unless it rules something out.
Use exactly these sections:

```
# Handoff - <short task title>
updated: <YYYY-MM-DD HH:MM>
branch: <current branch>

## Goal
<1-3 lines: what "done" means>

## State
<what works now, what is half-done>

## Decisions (and why)
- <decision> - <reason>

## Files touched
- path - <what changed>

## Next steps
1. <concrete, first step first>

## Ruled out
- <approach> - <why it failed>

## Verify with
<exact commands>
```

Then reply in one line: handoff saved, and tell the user they can now run `/clear` followed by `/pragmatist:pickup`.
