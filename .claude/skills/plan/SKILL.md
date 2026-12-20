---
name: plan
description: Create an implementation plan from an approved spec. Use when the user invokes /plan or asks to write a plan.
disable-model-invocation: true
---

Create a plan for the requested task, using the shared `cc:plan` skill.

## Synchronize with main

Before doing any planning work, synchronize the current branch with the actual remote main branch:

1. Confirm the working tree is clean with `git status --short`; if it is not, stop and report the existing changes.
2. Run `git fetch origin main`, then `git merge origin/main`.
3. Resolve every merge conflict, stage the resolutions, and complete the merge commit before continuing. If a conflict cannot be resolved confidently, stop and ask the user; never discard either side of a conflict.

Do not inspect or write a plan until the branch contains the fetched `origin/main` and the working tree is clean.
The only project-specific override is what the "User Steps" section should call out.

## Step Block wording override

In the "User Steps" section of the plan, "requires manual interaction Claude cannot perform" specifically means: Unity Editor scene/asset work, visual inspection in the Editor, or other hands-on Unity steps.

## Delegate

Invoke the `cc:plan` skill (from the `cc` plugin) with the override above. If that skill is not in this session's skill list, read `~/.claude/plugins/marketplaces/claude-tools/plugins/cc/skills/plan/SKILL.md` (or the matching cache copy under `~/.claude/plugins/cache/claude-tools/`) and follow it with the override above.

It handles index derivation, the constitution gate (`Docs/Constitution.md`), spec detection, architect sub-agent, and `plan-review` hand-off.
