---
description: Parent session - split a large task into parallel worker sessions (git worktrees) you can watch
argument-hint: "<the overall task>"
---

You are the PARENT session. Follow the `pragmatist:session-orchestration` skill. Task: $ARGUMENTS

1. Worth-it check: if the task does not split into 2-4 independent streams of real size, say so in 2 lines,
   recommend doing it in this single session, and stop unless the user insists.
2. Explore cheaply: use the `pragmatist:explorer` subagent for anything wider than a few files. Do not read code yourself beyond what decomposition needs.
3. Propose (and wait for OK):
   - the contract between streams (API/types/schema), if any
   - a task table: id, title, owned paths, depends_on, base branch
   - which shared hot files the parent keeps for integration
4. After OK, with `ORCH` = `<absolute repo root>/.claude/orchestra`:
   - write `ORCH/board.md` (goal, contract or contract-file path, task table, integration branch)
   - write one brief per task to `ORCH/tasks/T<n>.md` from the skill's `templates/brief.md`, with absolute paths filled in
   - create empty `ORCH/status/` and `ORCH/inbox/`
   - if the contract is a file, ask the user whether to commit it on the base branch before spawning
5. Spawn: for each task with no unmet dependency, run `hs-spawn T<n> <base>` (the plugin's `bin/` is on the Bash tool's PATH).
   If it printed commands instead of opening tmux windows, show them to the user to paste into new terminal tabs.
6. End with: tasks spawned, tasks waiting on dependencies, and "run /pragmatist:board any time to check progress".

From here on in this session: no feature code. Use /pragmatist:board to monitor and /pragmatist:integrate to merge.
