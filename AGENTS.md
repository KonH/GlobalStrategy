# GlobalStrategy

## Tech Stack
- **Engine:** Unity 6000.7.1f1
- **Language:** C#

## Shell

- The shell starts in the project root — never use `cd` before git commands, run them directly
- Never chain shell commands with `&&` — run each as a separate Bash tool call
- After any change under `src/`, finish by running `/dotnet-build Release` (see `.claude/rules/workflow.md`). Do not commit `Assets/Plugins/Core` DLLs.

## Configuration Index
- **Workflow & tool usage:** `.claude/rules/workflow.md`
- **Commit rules:** `commit` skill — `.claude/skills/commit/SKILL.md`
- **Update branch from main:** `update-branch` skill — `.claude/skills/update-branch/SKILL.md` — merges `main` in, auto-resolving the `bundleVersion`/`game_settings.json` version-bump conflict; leaves all other conflicts for manual resolution
- **Specify command:** `specify` skill — `.claude/skills/specify/SKILL.md` — creates `Docs/Specs/<YY_MM_DD_HH>_<name>/spec.md` before planning; feature work starts here
- **Plan command:** `plan` skill — `.claude/skills/plan/SKILL.md` — saves plans to `Docs/Specs/<YY_MM_DD_HH>_<name>/plan.md`, whether or not a `spec.md` accompanies them (technical-only plans use the same subdirectory format, just without a spec); `Docs/Plans/<index>_<name>.md` is legacy, kept only for existing entries
- **Plan review:** `plan-review` skill — `.claude/skills/plan-review/SKILL.md`
- **Implement:** `implement` skill — `.claude/skills/implement/SKILL.md`
- **Code review:** `code-review` skill — `.claude/skills/code-review/SKILL.md`
- **Constitution:** `Docs/Constitution.md` — non-negotiable architectural principles; checked by the plan command before finalising any plan
- **Spec style linter:** `python scripts/ci/check_spec_style.py [<spec-folder>]` — fails on implementation detail in `spec.md` (forbidden sections, file paths, code identifiers, tech-stack names); the `specify` skill runs it before presenting a spec for approval
- **Specs directory:** `Docs/Specs/` — home for spec+plan pairs produced by `/specify` + `/plan`
- **C# code style:** `.claude/rules/csharp/code_style.md`
- **Unity project structure:** `.claude/rules/unity/project_structure.md`
- **Unity asmdef format:** `.claude/rules/unity/asmdef.md`
- **Unity prefabs:** `unity-prefabs` skill — project prefab conventions; drive the open Editor via `unity-pipeline`
- **Unity UI implementation:** `.claude/rules/unity/ui_implementation.md`
- **Unity scenes:** `unity-scenes` skill — scene conventions, `EditorBuildSettings.asset` registration, silent-null `[SerializeField]`
- **Unity CLI (this project):** `.claude/rules/unity/unity_cli.md` — `unity open` / `unity close` take a positional path; `--project-path` / `UNITY_PROJECT_PATH` only on commands whose `--help` lists them (`status`, `command`, `recompile`, `pipeline install`/`upgrade`). After script edits `unity recompile` must succeed, then console errors via `unity-pipeline`. Play mode only through `unity-e2e-run`. User-level `unity-cli` (CLI/docs) and `unity-pipeline` (open Editor) skills come from installing the Unity CLI.
- **Map system architecture:** `.claude/rules/unity/map_system.md`
- **Map config generator:** `.claude/rules/unity/map_config_generator.md`
- **Province config generator:** `province-config-generator` skill — two-stage Python + `Game.Configs.Loader` pipeline
- **UI Toolkit architecture:** `.claude/rules/unity/uitoolkit.md` (details: `.claude/references/unity/uitoolkit.md`)
- **VContainer / DI:** `.claude/rules/unity/vcontainer.md`
- **Unity plugins (DLLs):** `.claude/rules/unity/plugins.md` — binaries are gitignored; regenerate with the `unity-plugins` skill **before** Unity Editor / CLI work (`python scripts/unity/ensure_plugin_dlls.py`). Opening the Editor also regenerates missing/stale DLLs.
- **Unity input handling:** `.claude/rules/unity/input.md`
- **ECS patterns:** `.claude/rules/unity/ecs_patterns.md`
- **Unity Editor scripts:** `.claude/rules/unity/editor_scripts.md`
- **Localization system:** `.claude/rules/unity/localization.md`
- **Font assets:** `.claude/rules/unity/fonts.md` — always restore `Assets/UI/Fonts/*.asset` unless the user explicitly asked to keep a font-asset change
- **Adding new locale keys (English + real Russian translation):** `localization` skill
- **Unity WebGL gotchas:** `.claude/rules/unity/webgl.md`
- **Game loop integration from UI:** `.claude/rules/unity/game_loop_integration.md`
- **Animation barriers:** `.claude/rules/animation_barriers.md`
- **Flag & org image assets:** `flag-assets` skill
- **Image generation (ComfyUI):** `image-generation` skill
- **Temporary scripts:** `.claude/rules/temp_scripts.md`
- **External dependency documentation:** `dependency-docs` skill — third-party libraries and anything the Unity CLI does not cover; Unity Editor/engine and Unity packages use the `unity-cli` skill `references/docs-workflow.md`
- **Shared Codex workflows:** project marketplace installs `cd@codex-tools`; thin adapters under `.agents/skills/` keep GlobalStrategy policy local and delegate generic mechanics to `cd:*`
- **Issue to PR:** `next-issue` skill — `.agents/skills/next-issue/SKILL.md` (Claude adapter `.claude/skills/next-issue/SKILL.md`); Linear HID issues → BB stage threads → one GitHub PR. Operator setup: `Docs/Automation/next-issue.md`. Provider roster (single source): `.agents/skills/next-issue/references/claim-stages.md`
- **Web client terminal commands:** `add-terminal-command` skill — checklist for keeping the debug terminal Tab completion and ECS inspector domain-id dropdowns working when adding or changing an `ICommand` type in `src/Game.Commands` **or** a domain-id field on `src/Game.Components` (attributes live in `src/Game.Common/ParamSuggestion.cs`; providers live in `src/Game.Commands.Text`)
- **Unity E2E play-step runs:** `unity-e2e-run` skill — file-handshake runner that drives the Editor in Play mode for agent verification (`.e2e/`, `Docs/E2E/flows/`). Run `unity-plugins` first.
- **Multi-agent meetings:** `meeting-schedule` / `meeting-join` / `meeting-start` skills — file-based (`Docs/Meetings/`) meetings between Claude, Codex, and Cursor agents on one machine/project; protocol defined in `.claude/skills/meeting-join/SKILL.md`, adapted for Codex under `.agents/skills/meeting-*/`; Cursor uses the Claude skill directly for schedule, with thin `(CURSOR)` `cursor-meeting-join` / `cursor-meeting-start` wrappers under `.cursor/skills/` for session identity (slash commands `/meeting-*` stay in `.cursor/commands/`)
