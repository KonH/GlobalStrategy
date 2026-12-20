---
name: implement
description: Implement an approved plan. Use when the user invokes /implement.
disable-model-invocation: true
---

Implement the plan, using the shared `cc:implement` skill. The project-specific addition is that interactive implementation of a plan touching Unity assets/scenes needs this checkout open in the Unity Editor, driven via `unity-pipeline`.

## Synchronize with main

Before doing any implementation work, synchronize the current branch with the actual remote main branch:

1. Confirm the working tree is clean with `git status --short`; if it is not, stop and report the existing changes.
2. Run `git fetch origin main`, then `git merge origin/main`.
3. Resolve every merge conflict, stage the resolutions, and complete the merge commit before continuing. If a conflict cannot be resolved confidently, stop and ask the user; never discard either side of a conflict.

Do not change code, assets, or tests until the branch contains the fetched `origin/main` and the working tree is clean.

## Unity CLI pre-flight override

- Before any Unity Editor work in an interactive session, run the `unity-plugins` skill (`python scripts/unity/ensure_plugin_dlls.py`). Plugin DLLs are gitignored. Target this checkout with `unity open <absolute-checkout>` (positional) and `--project-path` only on commands whose `--help` lists it — instance name `GlobalStrategy` is not enough (worktrees and extra clones share it). See `.claude/rules/unity/unity_cli.md`.
- In an interactive session, if the plan touches Unity assets or scenes: verify an Editor is ready for this workspace (`unity status --project-path <absolute-checkout>`) before starting. If none match, stop and ask the user to open **this** checkout (`unity open <absolute-checkout>`).
- If the plan only touches `src/` (plain C# project): skip the Editor check entirely.
- Brief each developer sub-agent on Unity CLI targeting (`unity open` positional; `--project-path` only where `--help` lists it) and `asmdef` format alongside the general code-style rules the skill already asks for.
- For steps touching `src/`: write the test for the new behavior first so it fails against the current code, then implement until it passes — never disable or weaken an existing test to force a pass, fix the underlying code instead.
- After any change under `src/`, finish by running `/dotnet-build Release` before handoff (see `.claude/rules/workflow.md`).

## Delegate

Invoke the `cc:implement` skill (from the `cc` plugin) with the overrides above. If that skill is not in this session's skill list, read `~/.claude/plugins/marketplaces/claude-tools/plugins/cc/skills/implement/SKILL.md` (or the matching cache copy under `~/.claude/plugins/cache/claude-tools/`) and follow it with the overrides above.

It handles plan discovery within `Docs/Specs/`, phase sizing, sub-agent orchestration, and the final `/code-review` pass.
