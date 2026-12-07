---
description: Review current changes with the reviewer subagent (keeps review reading out of this session's context)
argument-hint: "[base branch, default main/master merge-base]"
---

Delegate to the `pragmatist:reviewer` subagent. Base branch: "$ARGUMENTS" (if empty, use the merge-base with `main`, or `master` if `main` does not exist).

Pass the subagent: the base, and one line on what the change is meant to do (from this conversation).

When it returns, show its findings as-is. Then ask which `[must]`/`[should]` items to fix. Do not fix anything before the user answers.
