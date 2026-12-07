---
description: One-time pragmatist setup for the current project (project CLAUDE.md, .gitignore entries, project permissions)
argument-hint: "[optional notes about the project]"
---

Set up this project for the pragmatist plugin. User notes: $ARGUMENTS

1. Detect the stack cheaply. Look only at: the top-level file list, and manifests that exist among
   `go.mod`, `pubspec.yaml`, `Package.swift`, `*.xcodeproj`, `package.json`, `svelte.config.*`,
   `src-tauri/tauri.conf.json`, `Cargo.toml`, `Makefile`, `Taskfile.yml`, `justfile`, CI config in `.github/workflows/`.
   Do not read source files except to confirm a convention. For a monorepo, note each app folder.
2. Project CLAUDE.md:
   - If none exists (and no AGENTS.md): draft one from the template below, filling real commands
     from the manifests/CI. Leave out any section you cannot fill truthfully. Target <= 60 lines.
   - For a monorepo, also propose a short `CLAUDE.md` inside each app folder (e.g. `apps/mobile/`) holding only that app's commands and conventions.
   - If one exists: do not overwrite. Propose a diff that removes bloat and adds missing commands.
   - Show the draft and wait for OK before writing.
3. Ensure `.gitignore` contains (append only missing lines, under a `# pragmatist` comment):
   `.claude/handoff.md`, `.claude/orchestra/`, `.claude/settings.local.json`, `.claude/no-format`.
4. Permissions (a plugin cannot ship them, so they live in the project). Propose additions to
   `.claude/settings.json` `permissions.allow` for this project's real read-only and check commands only, e.g.
   `Bash(git status:*)`, `Bash(git diff:*)`, `Bash(git log:*)`, `Bash(hs-spawn:*)`, and the build/test/lint
   commands from step 1 (e.g. `Bash(flutter analyze:*)`, `Bash(go test:*)`, `Bash(npm run lint:*)`).
   Merge into an existing file without removing anything; keep `enabledPlugins` / `extraKnownMarketplaces` intact.
   Show the JSON and wait for OK.
5. Finish with a 3-line summary: stack detected, files written, anything the user should fill in by hand.

Template for step 2:

```
# <project name>

<one-line purpose>

## Commands
- Build: `<build>`
- Test (single): `<one test>`
- Test (all): `<all tests>`
- Lint/analyze: `<lint>`
- Run locally: `<run>`

## Layout
<3-8 lines: top-level folders and what lives where>

## Conventions
<only rules Claude cannot infer from the code: naming, state management, error style, API patterns>

## Do not
<generated files, vendored code, folders owned by another team, migrations that must not be edited>

## Gotchas
<env setup, flaky tests, platform quirks, codegen steps (e.g. build_runner, sqlc)>
```

## Last step: feature docs

Ask whether this project should keep living feature docs with perfectionist. If yes, tell the user
to type `/perfectionist:perfectionist-setup`; it runs only when the user types it.
