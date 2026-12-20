---
name: unity-scenes
description: >-
  GlobalStrategy scene conventions: drive the open Editor via the Unity CLI,
  build registration in EditorBuildSettings.asset, and the silent-null
  [SerializeField] gotcha. Load before creating, editing, registering, or
  debugging any .unity scene.
---

# Scenes (this project)

Drive scenes through the **open Unity Editor** with `unity-pipeline` (see
`.claude/rules/unity/unity_cli.md`). Always pass this checkout's absolute
`--project-path`. Discover commands with `unity command --query` / `unity commands --grep`.

Do not hand-edit `.unity` YAML while an Editor for this checkout is reachable.

Scenes must be created in the Editor (fixed header objects, `SceneRoots`, prefab
instances). Save through the Editor after changes.

## Scene registration

To include a scene in the build, add it to `ProjectSettings/EditorBuildSettings.asset`:

```yaml
m_Scenes:
- enabled: 1
  path: Assets/Scenes/Feature/SceneName.unity
  guid: <scene-guid>
```

- `guid` comes from the scene's `.meta` file (`guid:` field)
- Scenes not listed here are excluded from builds (but can still be loaded by path in the Editor)
- Order in `m_Scenes` determines the build index used by `SceneManager.LoadScene(int)`

The CLI does not replace this file; edit it directly when registering a new scene.

## Silent-null `[SerializeField]` on scene MonoBehaviours

When a `[SerializeField]` field is added to a C# class already instantiated in a
scene, Unity does **not** auto-populate it. It stays absent → null/default at
runtime, silently.

When wiring prefab instance parts in a scene, reference the **instance's** parts,
not the prefab asset's parts.

Wire it in the open Editor via `unity command`, then save the scene. To inspect
without the Editor, search the `.unity` YAML for the field name before assuming
it is assigned. TextAsset references typically use `fileID: 4900000`, `type: 3`,
and the asset's `.meta` guid.

## After script or scene edits

`unity recompile --project-path <absolute-checkout>` must succeed, then check
console errors (`unity command console status` / `console get --level error`).
Play-mode checks: `unity-e2e-run` only (see `unity_cli.md`).
