---
description: One-time harness setup for the current project (project CLAUDE.md, .gitignore entries, project permissions)
argument-hint: "[optional notes about the project]"
---

Set up this project for the claude-harness. User notes: $ARGUMENTS

1. Detect the stack cheaply. Look only at: the top-level file list, and manifests that exist among
   `go.mod`, `pubspec.yaml`, `Package.swift`, `*.xcodeproj`, `package.json`, `svelte.config.*`,
   `src-tauri/tauri.conf.json`, `Cargo.toml`, `Makefile`, `Taskfile.yml`, `justfile`, CI config in `.github/workflows/`.
   Do not read source files except to confirm a convention. For a monorepo, note each app folder.
2. Project CLAUDE.md:
   - If none exists: draft one from `~/.claude/harness/templates/project-CLAUDE.md`, filling real commands
     from the manifests/CI. Leave out any section you cannot fill truthfully. Target <= 60 lines.
   - For a monorepo, also propose a short `CLAUDE.md` inside each app folder (e.g. `apps/mobile/`) holding only that app's commands and conventions.
   - If one exists: do not overwrite. Propose a diff that removes bloat and adds missing commands.
   - Show the draft and wait for OK before writing.
3. Ensure `.gitignore` contains (append only missing lines, under a `# claude-harness` comment):
   `.claude/handoff.md`, `.claude/orchestra/`, `.claude/settings.local.json`, `.claude/no-format`.
4. If `.claude/settings.json` does not exist, propose a minimal one whose `permissions.allow` lists this project's
   real build/test/lint commands (e.g. `Bash(make test:*)`). Keep it small; the global harness covers the common ones.
5. Finish with a 3-line summary: stack detected, files written, anything the user should fill in by hand.
