---
name: unity-plugins
description: >-
  Regenerates gitignored Unity plugin DLLs under Assets/Plugins/Core from src/.
  MUST be loaded and followed before any Unity Editor, Unity CLI, Assets/Scripts,
  scene, prefab, play-mode, or E2E work starts — including when the Editor is
  already open. Also targets the Editor by this checkout's absolute project path
  (other GlobalStrategy clones and worktrees are different projects).
---

# Unity plugin DLLs

`Assets/Plugins/Core/*.dll` (and `*.deps.json`) are **not committed**. Unity
consumes them as local build output. Before touching the Editor, Unity CLI, or any
Unity-side asset/script, make sure those DLLs exist and are current, and that
CLI calls that reach an Editor target **this** checkout.

## When (mandatory)

Run this skill **before the first Unity action in the session**, whenever the
task will:

- use the Unity CLI (`unity status`, `unity command`, `unity recompile`, …)
- edit `Assets/Scripts/`, scenes, prefabs, UXML/USS, or ScriptableObjects
- run the `unity-e2e-run` skill
- otherwise need the Editor to compile against `src/` types

Skip only when the work is purely `src/` / docs / scripts and will not open or
drive Unity.

Unattended issue automation with no Editor still runs this if the run will
execute `/dotnet-build Release` for Unity-consumed types; it is cheap when
up to date.

## Steps

1. From the project root (no `cd`), run `python scripts/unity/ensure_plugin_dlls.py`
   (prefer `.venv\Scripts\python.exe` when that venv is present).

2. Read the command output:
   - `UP_TO_DATE:` — continue.
   - `REBUILDING:` / `REBUILT:` — continue. If the Editor will be driven next,
     wait with `unity status --until-ready --project-path <absolute-checkout>`
     (or `unity recompile`) so it picks up the new DLLs.
   - non-zero exit — read `.tmp/dotnet-build.log` (the script writes it) and
     **stop**. Do not start Unity work on missing/stale plugins.

3. Do **not** `git add` anything under `Assets/Plugins/Core/` except newly
   authored `*.dll.meta` files for a brand-new plugin assembly. Never commit
   `*.dll`, `*.pdb`, `*.deps.json`, or `*.xml` from that folder.

## Once per session: target this checkout

Do this **once** before the first Unity CLI call that reaches an Editor.

Every GlobalStrategy clone and git worktree usually appears as project name
`GlobalStrategy`. **Name is not identity.** Drive only the Editor whose
project root is this workspace.

1. Open this checkout with `unity open <absolute-checkout>` (positional; 1.4.0
   `open` has no `--project-path`). Close with `unity close <absolute-checkout>`.
   Pass `--project-path <absolute-checkout>` or `UNITY_PROJECT_PATH` only on
   commands whose `--help` lists that flag (`unity status`, `unity command`,
   `unity recompile`, `unity pipeline install`/`upgrade`). Agent shells are
   fresh per call — do not rely on a prior `export`. Global listings
   (`unity pipeline editors`) have no `--project-path`.
2. `unity status --project-path <absolute-checkout> --format json`: confirm an
   instance whose `project` is this workspace. If none: interactive work
   **stops** and asks the user to open **this** checkout (`unity open <absolute-checkout>`); unattended
   automation skips Editor driving.
3. If another Editor is open on a different path: do not send commands there.
   Ask the user to open this checkout. Do not close their other Editor for them.

CLI/docs: `unity-cli` skill. Open Editor: `unity-pipeline`. Project Play-mode policy: `.claude/rules/unity/unity_cli.md`.

## After `src/` edits

This skill does not replace the standing `/dotnet-build Release` requirement
in `.claude/rules/workflow.md`. After changing `src/`, still Release-build
(the ensure script will no-op if it already did). Still do not commit the DLLs.

## Editor-side counterpart

Opening Unity also regenerates missing/stale DLLs via
`Assets/Scripts/Editor/PluginDlls/PluginDllRegenerator.cs`. Do not wait on
that instead of this skill — agents must ensure plugins **before** they start
Editor work. Manual force: `GS/Plugins/Regenerate Core DLLs`.
