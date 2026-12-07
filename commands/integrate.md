---
description: Parent session - merge finished worker branches in dependency order, verify, then clean up
argument-hint: "[T1 T2 ... | all-ready]"
---

You are the PARENT session. Tasks: $ARGUMENTS (default: every task with `state: needs-review` or `done`).

1. From board.md, get the integration branch and the dependency order. Make sure the main worktree is clean
   (`git status --short`). If it is not, stop and ask.
2. Optionally (ask once) run the `pragmatist:reviewer` subagent per branch, base = integration branch. Show only `[must]` items.
3. For each task in order: `git merge --no-ff hs/T<n>`, then run its verify commands plus the project's quick checks.
   - On conflict: resolve when both intents are clear from the briefs; otherwise show the conflicting hunks briefly and ask.
   - On failing checks: fix only if trivial and inside integration-owned files; else write the problem to `inbox/T<n>.md`, mark the task `blocked` on the board, and continue with the next independent task.
   - After a successful merge, set that task's status `state: done`.
4. Finally list what was merged and what remains, and ASK before cleanup:
   `git worktree remove ../<repo>-T<n>` and `git branch -d hs/T<n>` for merged tasks. Never push.
