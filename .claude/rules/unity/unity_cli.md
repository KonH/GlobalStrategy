---
paths:
  - "Assets/**"
---

# Unity CLI (this project)

User-level skills installed with the Unity CLI: `unity-pipeline` for driving a running Editor (compile, C# eval, Play Mode, screenshots, scene/prefab edits); `unity-cli` for CLI, docs, and Editor/project management. This file is GlobalStrategy-only. Do not copy those skills into the repo.

The project's Pipeline package is `com.unity.pipeline` (install/update with `unity pipeline install --project-path <absolute-checkout>`). Play-mode verification recipes live in `unity-cli` `references/playmode-verification-loop.md`.

## Always target this checkout

Worktrees and extra clones share the project name `GlobalStrategy`. Name is not identity.

**Open** this checkout with a positional path (1.4.0 `unity open` has no `--project-path`):

```
unity open <absolute-checkout>
```

**Close** the same way: `unity close <absolute-checkout>` (positional; no `--project-path`).

Pass `--project-path <absolute-checkout>` or `UNITY_PROJECT_PATH` only on commands whose 1.4.0 `--help` lists that flag: `unity status`, `unity command`, `unity recompile`, `unity pipeline install`, `unity pipeline upgrade`. Do not `export` it in one shell call and omit the path on the next — agent shells are fresh per call. Never drive an Editor whose `project` is not this checkout.

```
unity status --project-path <absolute-checkout>
unity command --project-path <absolute-checkout> ...
unity recompile --project-path <absolute-checkout>
unity pipeline install --project-path <absolute-checkout>
```

Global listings have no `--project-path`: `unity pipeline editors`, `unity pipeline list-versions`, `unity commands --grep`.

## After script edits (mandatory compile gate)

- Write `.cs` files with the file tools (do not invent Editor script-create helpers).
- Then run `unity recompile --project-path <absolute-checkout>`. Require success: exit code 0 and no compile errors reported. Do not treat `unity status` as a compile check.
- Then check console errors (`unity-pipeline`): `unity command console status --project-path <absolute-checkout>` (`groundTruth.consoleErrors` must be 0, `compilationFailed` false) and `unity command console get --level error --project-path <absolute-checkout>`. Fix errors before continuing.
- Safe Mode: Pipeline does not load; `unity command` / `unity recompile` cannot connect. Follow `unity-cli` Safe Mode recovery (`unity status` lists compile errors). Do not fall back to hand-editing scenes/prefabs while an Editor for this checkout is supposed to be running.

## Scenes and prefabs

Drive the **open** Editor with `unity command` (`unity-pipeline`; discover names with `unity command --query` / `unity commands --grep`). Do not hand-edit `.unity` / `.prefab` YAML while that Editor is reachable. Scene build registration is still `ProjectSettings/EditorBuildSettings.asset` (see the `unity-scenes` skill).

When wiring prefab instance parts in a scene or prefab context, reference the **instance's** parts, not the prefab asset's parts.

## Play mode

Do not hand-roll synthetic input or interrupt an active human play session.

Agent Play-mode runs go through this project's E2E runner (`unity-e2e-run` skill) only. The runner uses the real Input System stack, refuses to start while a session is active, and restores the Editor afterwards.

Do not use `unity command editor.playmode start` (or equivalent) to self-test, unless the user explicitly asked for that, or you are operating the E2E runner.

After a change the E2E runner cannot reach, describe it and ask the user to try it in Play mode.

## Pre-flight

Before the first Unity Editor / CLI action in a session, run the `unity-plugins` skill (`python scripts/unity/ensure_plugin_dlls.py`). Plugin DLLs are gitignored.
