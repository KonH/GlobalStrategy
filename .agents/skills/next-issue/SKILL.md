---
name: next-issue
description: Take the next eligible Linear Todo issue in the Hidden-council (HID) team, or the HID-N / Linear URL given, and drive it through BB stage threads in one worktree to a GitHub PR for KonH/GlobalStrategy. Use for `next-issue`, `next-issue HID-N`, or `next-issue HID-N recover`.
---

# Next Issue

Linear issue → BB stage threads in one managed worktree → one GitHub PR (`Fixes HID-N`). Done is set by Linear's native GitHub automation on merge, never by this skill.

Operator setup: `Docs/Automation/next-issue.md`.

## Inputs

- `next-issue` — select per §2. Never ask for an issue choice.
- `next-issue HID-N` or a Linear issue URL — that issue.
- `next-issue HID-N recover` — explicit same-operator recovery (§3).

## Rules

- Linear access: `bb mcp-gateway call linear__<tool> --args '<json>' --json`, or the loaded `mcp__bb__linear__*` tools. Windows PowerShell: escape inner quotes, `--args '{\"id\":\"HID-7\"}'`. `--args -` is not supported. Same tool names either way.
- Never pass a URL to `get_issue`; it returns 400. Parse it first (§2).
- One coordinator at a time (§1 step 7).
- Linear writes: the §4 claim only. No Linear comments. Never set Done, Canceled or Duplicate.
- GitHub: stage writers commit locally only. Only the coordinator publishes after all gates (§7). Never push to `main`, merge, close, or delete branches. Child threads never publish.
- Stage prompts may include the issue requirements a stage needs. PR titles, bodies and commit messages are written from the diff. Do not copy the Linear description or comments into them. The repo is public.
- No custom poller, no stored tokens. Use the operator's existing `gh`, Linear and BB auth.

## Stage roster

Single source: `references/claim-stages.md` (table and provider rules). Resolve provider/model at spawn time from that file.

## Procedure (load on demand)

Before acting on a section, read the matching reference. Every requirement in those files still applies.

- Preflight, select, provenance: `references/preflight.md` (sections 1-3)
- Claim, environment, stage spawn, writer replacement: `references/claim-stages.md` (section 4)
- Ledger, usage collection, gates, publish, stop conditions: `references/ledger-gates.md` (sections 5-8)
