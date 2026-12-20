---
name: unity-prefabs
description: >-
  GlobalStrategy prefab conventions: drive the open Editor via the Unity CLI,
  EditorBuildSettings is not involved, silent-null [SerializeField] gotcha,
  and project prefab layout. Load before creating, editing, or debugging any
  .prefab or prefab variant.
---

# Prefabs (this project)

Drive prefabs through the **open Unity Editor** with `unity-pipeline` (see
`.claude/rules/unity/unity_cli.md`). Always pass this checkout's absolute
`--project-path`. Discover commands with `unity command --query` / `unity commands --grep`;
do not invent Editor tool names.

Do not hand-edit `.prefab` YAML while an Editor for this checkout is reachable.

When wiring prefab instance parts in a scene or prefab context, reference the
**instance's** parts, not the prefab asset's parts.

## Project conventions

- Prefabs live under `Assets/` mirroring Scripts feature folders (see
  `.claude/rules/unity/project_structure.md`).
- MonoBehaviour script GUID comes from the `.cs.meta`. Serialized fields use the
  C# field name in YAML if you must inspect a file.
- Prefab variants store only deltas (`PrefabInstance` / `m_Modifications`).
  `target.fileID` is the object's fileID inside the **base** prefab;
  `target.guid` is the base prefab's `.meta` GUID.

## Silent-null `[SerializeField]`

Adding a `[SerializeField]` to a MonoBehaviour already used on a prefab does
**not** auto-populate the field. It stays absent → null/default at runtime, no
error. Assign it in the Editor via `unity command`, then save the prefab. If
you inspect YAML, search for the field name before assuming it is wired.

## After script or prefab edits

`unity recompile --project-path <absolute-checkout>` must succeed, then check
console errors (`unity command console status` / `console get --level error`).
Save the prefab through the Editor, not by rewriting YAML.
