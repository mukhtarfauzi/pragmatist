---
name: session-orchestration
description: Protocol for running one parent Claude Code session that coordinates several visible child (worker) sessions in git worktrees, communicating only through small files. Use with /pragmatist:orchestrate, /pragmatist:worker, /pragmatist:board and /pragmatist:integrate, or whenever the user wants parallel sessions they can watch.
---

# Parent/child session orchestration

The user runs one **parent** session and 2-4 **worker** sessions, each in its own git worktree and terminal,
so they can watch and steer every session. Sessions never read each other's transcripts; they talk through
small files. This keeps every context small, which is what keeps it cheap and sharp.

## When it is worth it (check before starting)
Use only if the work splits into streams that are independent, each roughly 30+ minutes, touching mostly
different files. Otherwise tell the user a single session (plus the `pragmatist:explorer` subagent) is cheaper, and stop.
Cost scales with the number of sessions: 4 workers is about 4x the tokens.

## Shared directory
Everything lives in the **main** worktree at `<main-repo>/.claude/orchestra/` (gitignored). Always use the
absolute path, because workers run in other folders.

```
.claude/orchestra/
  board.md          parent only: goal, contract, task table
  tasks/T1.md       parent writes, worker reads: the brief
  status/T1.md      worker writes (overwrite), parent reads: <= 20 lines
  inbox/T1.md       parent appends answers/steering, worker reads at checkpoints
```

## Roles
**Parent**: decompose, define contracts, write briefs, spawn, read status, answer questions via inbox, integrate.
It does not write feature code and never opens worker transcripts or diffs in full; at most `git diff --stat <branch>`.

**Worker**: does exactly one brief, edits only files it owns, updates its status file at each checkpoint,
reads its inbox at each checkpoint, never merges, never touches other branches.

## Decomposition rules
1. **Contract first.** If streams share an interface (API between Go backend and Flutter/Swift/Svelte client,
   DB schema, shared types), the parent writes it into board.md (or a contract file committed on the base branch)
   *before* spawning. Workers code against it; changing it is a question for the parent, not a local edit.
2. **File ownership.** Every brief lists owned paths/globs. Shared hot files (`go.mod`, `pubspec.yaml`,
   `package.json`, routers, DI setup, migrations index) belong to exactly one task, or to the parent at integration.
3. **2-4 workers.** More than that costs more in coordination than it saves.
4. Each brief must stand alone: a worker has no memory of the parent conversation.

## Brief format (tasks/T<n>.md)
Use `templates/brief.md` from this skill. It holds: goal, definition of done, owned paths, read-only references,
contract, constraints, setup and verify commands, orchestra dir, status path, inbox path.

## Status format (status/T<n>.md), overwritten by the worker
Use `templates/status.md`. `state:` is one of `in-progress`, `blocked`, `needs-review`, `done`.
Checkpoints: after the first plan, after each meaningful milestone, when blocked, and when done.

## Spawning
From the main worktree: `hs-spawn T1 [base-branch]` (the plugin's `bin/`, on the Bash tool's PATH while the plugin is enabled). It creates `../<repo>-T1` on branch
`hs/T1`, runs `.claude/worktree-setup.sh` if the repo has one (e.g. `flutter pub get`, `npm ci`), and opens a
tmux window running `claude "/pragmatist:worker <abs brief path>"`. Outside tmux it prints the command for the user to
paste into a new terminal tab.

## Integration
Merge `done` tasks in dependency order into the integration branch, run the verify commands after each merge,
resolve conflicts (ask when intent is unclear), then offer to remove worktrees and `hs/*` branches. Ask before deleting anything.

## Official alternative
Recent Claude Code versions have an experimental **agent teams** feature (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`)
where a lead session coordinates visible teammate sessions with a shared task list. If the user has it, the same
rules (contract first, file ownership, 2-4 teammates, short status) still apply.
