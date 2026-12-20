# Plan: Update to Editor 6000.7.1f1

## Spec

Source: `Docs/Specs/26_12_20_11_update-editor-6000-7-1f1/spec.md` (approved at `4e26a21a`).

**Intent.** Pin the project to Unity 6000.7.1f1 (revision d6f3d73be958, up from 6000.6.2f1) with no change in game behaviour or look.

**Acceptance, by group.** (1) Carry over the edits the editor already generated on the operator's checkout, including every package version change; nothing re-derived, no extra upgrades, unrelated edits and the source checkout itself untouched; git-sourced packages stay on their pins; small own-code/tool-script adjustments keep behaviour and are recorded. (2) Pinned to 6000.7.1f1 with revision; opens with no version prompt and zero console errors after first import; docs name 6000.7.1f1 as the current version; notes naming an older version as where a limitation was observed stay as dated history. (3) Release build of the logic solution passes (warnings stay errors); existing tests pass, none removed or weakened. (4) Both scripted play flows pass; bounded EN + RU manual session passes; styling checked against the changed style-priority rule; play mode with URP global settings present keeps the editor open. (5) Local web release build with the existing profile succeeds, keeps compression; plays a few turns in a browser; a save survives a reload. (6) Release-page known issues checked and recorded; an unfixable regression is reported with options.

**Out of scope.** Other package upgrades, CI/deploy/publish, before/after comparisons, new release features, gameplay/UI/localization changes, re-testing older-version limitations, keeping 6000.6.2f1 openable.

## Goal

Land the editor-generated migration in this worktree, then prove it locally. No game code or behaviour changes. Expected diff is about 110 lines of JSON/YAML plus a few doc lines, so no Technical Mapping; anchors are in the steps.

## Approach

**Carry-over by patch, allowlist only.** The source checkout (`C:/Users/KonH/Git/GlobalStrategy`, HEAD `c3ba1ff5` = this branch's `origin/main` base) is read-only. The migration allowlist is five tracked paths plus one untracked file:

| Path | Why it belongs |
|---|---|
| `Packages/manifest.json`, `Packages/packages-lock.json` | Editor-bumped registry packages (URP 17.7.0, Input System 6.7.0 now built-in, test-framework 1.9.0, timeline/ugui 6.7.0/2.7.0, 2D feature set, etc.) plus new built-in modules. Git packages (unity-mcp, UniTask, VContainer 1.18.0) have no changed lines, so their pins hold. |
| `ProjectSettings/ProjectVersion.txt` | The pin: `6000.7.1f1 (d6f3d73be958)`. |
| `ProjectSettings/ProjectAuditorSettings.asset` | Serialization of the auditor settings changes with project-auditor-rules 1.0.3 → 3.2.0 (script ref, class identifier, dropped default thresholds). Editor tooling only. Inferred from the diff, not from a release note. |
| `ProjectSettings/UIToolkitProjectSettings.asset` (new) | Created by the editor; records the new theme-priority default (`m_EnableLegacyThemePriority: 0`). This is the settings side of the release's style-priority change. |
| `Assets/Scripts/Editor/Textures/UiTexturePostprocessor.cs` (one line) | `spriteGenerateFallbackPhysicsShape` → `spriteGenerateFallbackPhysicsOutline`, same boolean and value. Both names exist in the 6000.7.1f1 editor assembly, so the old one is a forwarder or obsolete member; the implementer confirms from the first compile's console. |

**Excluded.** The tracked-but-deleted `Assets/Plugins/Core/*.meta` entries (plugin metadata for gitignored DLLs; deletion is local cleanup, not migration), untracked `.vsconfig`, and anything else that shows up. `ProjectSettings/ProjectSettings.asset` and `Assets/Configs/game_settings.json` are unmodified in the source and **must not be copied**: here they hold the branch's bumped `2.51` (source has `2.49`), and `/commit` bumps them per commit.

**Mechanics.** Generate the patch with Git's own output option, using an absolute path under this worktree's `.tmp/` (no shell redirect): `git -C C:/Users/KonH/Git/GlobalStrategy diff --output=<absolute worktree>/.tmp/migration.patch -- <the five tracked allowlist paths>`. Run `git apply --check` on it here, then `git apply`. Copy `ProjectSettings/UIToolkitProjectSettings.asset` as the single untracked file (read from the source, write here). The patch avoids CRLF/LF drift from the source's working copy. Never write to the source checkout, its `Library/`, or its open Editor; never edit a package file.

**Whitespace allowance.** The generated auditor asset adds one line with trailing whitespace (`SuppressedDiagnostics: `), which `git diff --check` flags. The only permitted deviation from the source content is stripping trailing whitespace on added lines of `ProjectAuditorSettings.asset` in this worktree. YAML keys and values stay identical. Every other carried file must match the source content exactly, ignoring line-ending conversion.

**Style-priority rule.** The generated settings keep the new priority rule on. Fix any visual difference in USS to keep the intended look. Flipping `m_EnableLegacyThemePriority` is a persistent compatibility fallback and needs the operator's approval, via options, before use.

**Own-code adjustments.** The one-line rename above is the only known one. Any further change needed to compile or run on 6000.7.1f1 must keep behaviour and be listed in the handoff. If the fix is not small, report options instead.

**Task record.** Results (adjustments, known-issue verdicts, validation output) go into the implementation handoff, which becomes the PR body. No new repo file.

**Known-issue triage** (release page, 8 issues, re-read at implementation). Pre-checked against the repo:

- UUM-166252 (editor closes on Play Mode when a content directory's root asset references URP Global Settings): the project has `Assets/UniversalRenderPipelineGlobalSettings.asset` referenced by `GraphicsSettings`, and no content-directory code. The risk is real, so it is verified by the E2E play-mode runs. A closing editor in either run is a blocker; report it with options.
- UUM-167274 (CS0433 on .NET Framework API level): the project uses level 6, .NET Standard. Not applicable; the first compile confirms.
- UUM-167223 (Addressables): no Addressables. UUM-164737 (ModelImporter.clipAnimations): no usage. UUM-168088 (custom uGUI layout scripts): none in the project. Burst/MPPM (UUM-163863), Accelerator (UUM-165903) and Metal on macOS (UUM-164727): no MPPM use, no Accelerator, Windows only. Not applicable.
- Nothing on the page is WebGL-specific.

## Agent Steps

Steps 1 to 4 need no Editor.

- [ ] **1. Preflight** — `git status --short` is clean, `origin/main` is merged, source checkout is still at `c3ba1ff5` with the same working-copy diff. Record the first version check: `bundleVersion` equals `game_settings.json` `version`.
- [ ] **2. Carry over the migration** — the patch edits `Assets/Scripts`, so load `unity-plugins` first and run `python scripts/unity/ensure_plugin_dlls.py` (no Editor needed; this also keeps plugin metadata from being orphaned later). Then build and apply the patch and copy the settings asset per Approach. Run `git apply --check` first. Confirm `git status` shows exactly the allowlist, the auditor asset differs from the source only by that trailing whitespace, and the lock diff has no changed git-source or `hash` lines.
- [ ] **3. Docs and instructions** — set the current editor version to `6000.7.1f1` in `AGENTS.md` (line 4), `CLAUDE.md` (line 4) and `README.md` (line 135, now "6000.5.x"). Grep the repo for other current-version statements (rules, skills, `Docs/CI`, workflows use `unityVersion: auto`, so none expected). Leave as dated history: `.claude/rules/unity/uitoolkit.md` (6000.5.5f1 limitation sections), `Assets/UI/Gallery/Gallery.uss` (6000.4.1f1), and spec/plan archives.
- [ ] **4. Logic solution** — before this step, load `dotnet-build` and `dotnet-test`. Run `dotnet build src/GlobalStrategy.Core.sln -c Release` and the full test run. Both are expected to pass; warnings-as-errors stays on. The migration changes nothing under `src/`.
- [ ] **5. Editor lifecycle (this worktree's own Editor)** — `unity-plugins` (loaded in step 2) applies to every Editor and MCP action here; re-run its ensure script if `src/` changed since, *before* opening the Editor.
  - Launch `C:\Program Files\Unity\Hub\Editor\6000.7.1f1\Editor\Unity.exe -projectPath <this worktree> -logFile .tmp/unity-editor.log` (the version is installed and the operator's source project is already open on it, so a second instance on a different project path is expected). Record the PID.
  - First import builds a fresh `Library/` here, and it is slow. Wait for import and compile to finish. Do not copy or link the source checkout's `Library/`.
  - Pin MCP per `unity-plugins`. The source Editor also appears as `GlobalStrategy`; match on project root and send nothing but the identity probe to it. If no instance matches (for example an MCP port clash), stop and report.
  - Verify the first import has zero console errors (`read_console` errors; the log file is the fallback), and that the Editor shows no version prompt.
- [ ] **6. E2E flows and EN/RU session** — load `unity-e2e-run`.
  - Run `new_game_to_map`, then `load_save_to_map`. The runner makes its own save and uses isolated saves, so nothing of the user's is touched. Read both reports. This also exercises play mode with the URP global settings present.
  - EN/RU scratch flow under `.e2e/scratch/`. The runner only initializes the locale to the default at the start of a run (`E2ERunIsolation`, `E2ERunnerHost.ApplySeededLocale`); nothing pins it afterwards, so a step can change it. Per the E2E spec, a preference changed by a run is restored at run end; check that the user's language preference reads the same before and after the run. Confirm this on the first run from the first Russian screenshot; if the switch does not take effect, report that instead of working around it.
  - Flow outline: in English, `btn-settings` to open Settings (capture), `btn-back`; play through new game, org, map and HUD; select a country (`selectCountry`); save and load through the UI; advance ten turns with a wait on game date or the time controls; capture at each point. Repeat with `btn-lang-ru` clicked first. Never click `btn-delete-saves`, `btn-reset-defaults` or `btn-reset-tutorials`.
  - The agent reads each step's screenshot and console log for text, icons, layout and style-priority differences, and checks the console for errors. Anything the step kinds cannot drive (for example a tooltip hover or a province pick, if no step reaches it) and anything the screenshots leave unclear are the only residue handed to User Step 1.
  - Any script-level adjustment goes in the record.
- [ ] **7. Local web build** — close this worktree's Editor first, using the recorded PID and a graceful close, because a batch build needs the project unopened. Then run `Unity.exe -batchmode -quit -projectPath <worktree> -activeBuildProfile "Assets/Settings/Build Profiles/Web - Desktop - Release.asset" -build .tmp/web-build -logFile .tmp/unity-build.log`. This is the same profile CI uses; there is no local build script, and none is added. Confirm exit code 0, zero errors in the log, and Brotli output (`*.br` files; the profile and `ProjectSettings.asset` both carry `webGLCompressionFormat: 2`). Serve `.tmp/web-build` with a throwaway static server script under `.tmp/` (kept outside the build folder) on one fixed localhost port for the whole check. It must send `Content-Encoding: br` for `.br` files with the type of the underlying file: `application/wasm` for `.wasm`, `application/javascript` for `.js`, `application/octet-stream` for `.data`, `text/html` for `.html`. A fresh origin keeps IndexedDB test data away from other sites, and a fixed port keeps the origin constant across the reload.
- [ ] **8. Browser validation (full spec scope)** — with any available browser automation, on the one origin from step 7: load the page and confirm it starts, renders and responds to input; check the console for errors; run the same bounded session as the spec in English and in Russian (main menu and settings, map and HUD, country and province selection, one tooltip, ten turns in each language); save (watch for the `[PersistentStorage] FS.syncfs` console lines, per `.claude/rules/unity/webgl.md`); on the same origin reload the page, confirm the saved game is listed, load it and continue playing. Capture screenshots as evidence. If canvas input or the save-and-reload cannot be driven, hand only that remainder to User Step 2.
- [ ] **9. Cleanup and audit** — close the worktree Editor if reopened. Run `git status`: restore `Assets/UI/Fonts/*.asset` noise and any deleted `Assets/Plugins/Core/*.meta` with `git restore`. Any other diff outside the allowlist: stop and report it with options; do not silently keep or drop it. Delete `.tmp/` files created by this run (build output last, after User Step 2 is confirmed). Verify `git diff --check`.
- [ ] **10. Commit** — follow `.claude/commands/commit.md` (version bump in `ProjectSettings/ProjectSettings.asset` and `game_settings.json` kept equal, font restore, stats scan best-effort). Stage the allowlist, docs and bumps by name. Do not commit `Assets/Plugins/Core` binaries. Do not push; the coordinator owns that.

## User Steps

The agent does everything it can first, including reading screenshots. Only the unavoidable residue goes to the user.

### 1. Residue of the EN + RU session (only what Agent Step 6 could not drive or judge)

Needed only if the scratch flow and screenshot review leave something open: for example a tooltip, a province pick, or a screen whose text, icons or layout the agent cannot judge from screenshots. The agent reopens this worktree's Editor (same lifecycle as Agent Step 5) and lists exactly which items remain, in which language. The user checks those, plus any style-priority difference they notice. If anything is hands-on in the real Editor, the Editor's saves live in the real user save folder and the language is a user preference: use one clearly named test save (for example `hid-10-check`), delete only that save afterwards, and set the language back to the original value.

### 2. Browser residue (only what Agent Step 8 could not do)

Start from the served build on the same origin. Play a few turns, save, reload the same URL, confirm the save is still there. The agent removes the build folder afterwards. Clearing browsing data is never part of this.

## Tests

No new tests: the migration touches no `src/` code and no behaviour. Existing suites run unchanged (Agent Step 4). Existing E2E flows run unchanged (Agent Step 6). No test is removed, skipped or weakened. Pass criteria: Release build and the test suites exit 0; both committed E2E reports end on the Map screen with no console errors; the EN and RU scratch runs have reports and screenshots for every listed point; the build log has no errors; the web build output has Brotli files.

## Constitution Check

No conflicts found — plan aligns with all principles. URP, UI Toolkit, ECS-in-`src/`, VContainer and assembly layout are untouched. It sits in `Docs/Specs/<YY_MM_DD_HH>_<name>/`, follows the approved spec, and adds no `.asmdef` or style rule exceptions.

Use the implement skill to start working on the plan or request changes.
