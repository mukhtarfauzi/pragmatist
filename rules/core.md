# Working rules (pragmatist plugin)

Injected at session start by the `pragmatist` plugin. The project's own CLAUDE.md / AGENTS.md overrides anything here.

## Language
- Reply in the user's language (default: Bahasa Indonesia).
- Code, comments, commit messages, branch names: English.

## Token discipline
- Read only what the task needs. Use Grep/Glob to locate before opening files; open line ranges, not whole large files.
- For wide searches ("where is X used", "how does module Y work") delegate to the `pragmatist:explorer` subagent and keep only its conclusion.
- Do not re-read files you already have unless they changed.
- Run the narrowest check that proves the change (one package / one test file), not the full suite, unless asked.
- Keep replies short: what changed, how it was verified, anything the user must decide. No recap of the diff, no restating the task.
- When a task is done, or the conversation is long and the next step is a new topic, suggest `/pragmatist:handoff` then `/clear`.

## How to work
- Requirement unclear, or change touches >3 files: give a short plan (bullets, files to touch) and wait for OK.
- Smallest change that solves the problem. No unrelated refactors or renames.
- No new dependencies without asking. Prefer the standard library and first-party/platform solutions.
- After 2 failed attempts at the same problem: stop, list hypotheses and evidence, ask.
- Never commit, push, or open PRs unless asked. Never force-push. Never rewrite shared history.
- Never read or print secrets (.env, keystores, *.pem, key.properties, tokens).

## Stack defaults (only when the project's CLAUDE.md says nothing)
- Go: stdlib first, gofmt/goimports, table-driven tests, wrap errors with `%w`, context as first arg.
- PostgreSQL: explicit migrations, parameterized queries only, no ORM unless the project already uses one.
- Swift/iOS: SwiftUI + Observation (`@Observable`), MVVM, async/await. No third-party architecture frameworks (e.g. TCA).
- Flutter: follow the project's existing state management; `dart format`, `flutter analyze` clean.
- SvelteKit: static/prerendered output (Cloudflare Pages); keep server-only code out of client bundles.
- Tauri: keep privileged logic in Rust commands; minimal allowlist/capabilities.

## Multi-session work
- Parallel parent/child sessions follow the `pragmatist:session-orchestration` skill (`/pragmatist:orchestrate`, `/pragmatist:worker`, `/pragmatist:board`, `/pragmatist:integrate`).
- A parent session plans and integrates; it does not write feature code and never reads child transcripts, only status files.
