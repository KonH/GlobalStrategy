---
name: specify
description: Capture feature intent and acceptance criteria before planning. Use when the user invokes /specify or asks to write a spec.
disable-model-invocation: true
---

Capture feature intent and acceptance criteria before planning begins, using the shared `cc:specify` skill.

## Synchronize with main

Before doing any specify work, synchronize the current branch with the actual remote main branch:

1. Confirm the working tree is clean with `git status --short`; if it is not, stop and report the existing changes.
2. Run `git fetch origin main`, then `git merge origin/main`.
3. Resolve every merge conflict, stage the resolutions, and complete the merge commit before continuing. If a conflict cannot be resolved confidently, stop and ask the user; never discard either side of a conflict.

Do not begin research or write a spec until the branch contains the fetched `origin/main` and the working tree is clean.

## Delegate

Invoke the `cc:specify` skill (from the `cc` plugin). If that skill is not in this session's skill list, read `~/.claude/plugins/marketplaces/claude-tools/plugins/cc/skills/specify/SKILL.md` (or the matching cache copy under `~/.claude/plugins/cache/claude-tools/`) and follow it.

It handles index derivation, the architect sub-agent, spec format, and approval gate.
