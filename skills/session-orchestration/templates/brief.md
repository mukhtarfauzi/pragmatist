# T<n> - <title>

orchestra_dir: <ABSOLUTE path to main repo>/.claude/orchestra
status_file:  <orchestra_dir>/status/T<n>.md
inbox_file:   <orchestra_dir>/inbox/T<n>.md
branch:       hs/T<n>
base:         <base branch>
depends_on:   <none | T1 ...>

## Goal
<2-4 lines>

## Definition of done
- [ ] <observable outcome>
- [ ] tests for new logic pass: `<command>`

## You own (may edit)
- <path/glob>

## Read-only references
- <path> - <why it matters>

## Contract (do not change; ask via status if it must change)
<API shape / types / schema, or a path to the contract file>

## Constraints
- <e.g. no new dependencies; follow existing state management; keep public API stable>

## Setup / verify
- setup: `<command or "none">`
- verify: `<narrow commands>`
