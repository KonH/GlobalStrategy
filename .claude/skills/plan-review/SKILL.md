---
name: plan-review
description: Independently review the latest plan against project rules. Use when the user invokes /plan-review, or when plan hands off to a review pass.
---

Review the latest plan, using the shared `cc:plan-review` skill. The only project-specific addition is which rule categories to check.

## Rule categories override

When the skill's sub-agent reads "relevant project rules for the plan's scope," that means Unity, ECS, UI, and C# rules under `.claude/rules/` for this project specifically.

## Delegate

Invoke the `cc:plan-review` skill (from the `cc` plugin) with the rule categories above. If that skill is not in this session's skill list, read `~/.claude/plugins/marketplaces/claude-tools/plugins/cc/skills/plan-review/SKILL.md` (or the matching cache copy under `~/.claude/plugins/cache/claude-tools/`) and follow it with the override above.

It handles plan discovery, spawning the review sub-agent, and presenting concerns.
