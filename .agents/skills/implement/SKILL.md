---
name: implement
description: Implement a GlobalStrategy plan with synchronization, Unity CLI policy, and required Release validation.
---

# Implement

Follow `.claude/skills/implement/SKILL.md` for GlobalStrategy synchronization, Unity CLI policy, and repository rules. When it reaches its Claude delegate, invoke `cd:implement` instead of `cc:implement`.

When the plan will touch Unity, run the `unity-plugins` skill first — open with `unity open <absolute-checkout>`, and pass `--project-path` only on commands whose `--help` lists it. Do not drive a different GlobalStrategy clone or worktree. When changes touch `src/`, finish with the project `dotnet-build` skill in Release mode as required by `.claude/rules/workflow.md` (do not commit plugin DLLs).
