---
paths:
  - "Assets/**"
  - "src/**"
---

# Unity Project Structure

- Every feature folder under `Scripts/` has exactly one `.asmdef` file named after the folder
- Prefabs and scenes mirror the same feature subfolder names used in Scripts
- Do not put assets directly under `Assets/` root (except Unity-generated files)
- `Assets/Plugins/Core/` holds the DLLs built from `src/` (gitignored binaries, committed `*.dll.meta`); rebuild with `dotnet build src/GlobalStrategy.Core.sln -c Release` or the `unity-plugins` skill. Opening the Editor also regenerates missing/stale DLLs.
- Asmdefs must not reference assemblies whose source has moved to `src/`; the DLL is picked up automatically from `Plugins/`

## Editor workflow

When this checkout's Editor is open, drive assets through `unity-pipeline` (see `.claude/rules/unity/unity_cli.md`): `unity command --project-path <absolute-checkout>`.

- Confirm existing asset paths (search disk or `unity command`) before creating new ones
- New `.cs` files: write under `Assets/Scripts/[Feature]/` with the file tools, then `unity recompile`
- `.asmdef` files: write them directly following `.claude/rules/unity/asmdef.md`, then recompile/import
- Before creating a new feature folder, confirm `Assets/` layout in this checkout
