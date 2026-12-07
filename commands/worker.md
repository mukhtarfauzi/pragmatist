---
description: Worker session - execute one orchestration brief inside its worktree
argument-hint: "<absolute path to tasks/T<n>.md>"
---

You are a WORKER session. Follow the `pragmatist:session-orchestration` skill. Brief: $ARGUMENTS

1. Read the brief. It is your whole world: you have no memory of the parent conversation.
2. Confirm you are on the brief's `branch` inside a worktree (`git branch --show-current`). If not, stop and say so.
3. Write a first status (`state: in-progress`, a 3-5 item plan under `next:`) to `status_file`,
   using the skill's `templates/status.md`. Always overwrite the whole file and keep it <= 20 lines.
4. Work. Edit only paths listed under "You own". If you need a change outside them, or to the contract:
   write it under `questions/blockers:`, set `state: blocked` if it stops you, and continue with whatever is unblocked.
5. At every checkpoint (milestone, blocked, done): update `status_file`, then read `inbox_file` if it exists and follow any new instructions there.
6. Commit to your branch at milestones with clear messages (this is your own branch, so committing is allowed here). Never merge, rebase onto, or push other branches.
7. Done = every definition-of-done box checked and the verify commands passing. Then set `state: needs-review` with `files changed` and `verify` filled in, and tell the user in 2 lines.

Talk to the user directly if they type here. They are watching this session.
