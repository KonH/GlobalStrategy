# Spec: Update to Editor 6000.7.1f1

## Feature Intent

As a developer working on the game, I want the project to be pinned to and fully working on editor release 6000.7.1f1 (revision d6f3d73be958, released 2026-12-17), moving up from 6000.6.2f1, so that everyone — local machines and automated builds — develops, tests and ships on the same current release without regressions in the game's behaviour, look, or build output.

## Acceptance Criteria

Legend: `Precondition => Action => Outcome`, grouped under a shared precondition.

- The project is pinned to the target release
  - developer reads the project's recorded editor version => it states 6000.7.1f1 with revision d6f3d73be958, and no other editor version
  - developer opens the project in the 6000.7.1f1 editor => it opens directly, without a "wrong editor version" prompt, an upgrade dialog that is still pending, or a request to change anything further
  - developer reads the project documentation, contributor instructions and rule notes => every statement of "the editor version this project uses" names 6000.7.1f1; no statement still names 6000.5.5f1 or 6000.6.2f1 as the current version
  - developer reads notes that describe version-specific limitations (for example, behaviours attributed to older editor versions) => each is either left as a clearly dated historical note or re-checked on 6000.7.1f1 and updated; none claims to apply to 6000.7.1f1 without having been checked

- The project is opened for the first time on 6000.7.1f1 from a clean checkout
  - developer waits for import and script compilation to finish => zero errors appear in the editor console
  - developer compares the warnings against those produced on the previous version => no new warning categories appear; any warning newly caused by the upgrade is either fixed or listed with a reason it is accepted
  - developer inspects the working tree after the first open => the only changes are the intended version pin, the intended package changes, and settings or asset files the editor re-saves in the new format; no stray generated files, no changes to the font atlas assets, and no compiled plugin binaries are staged
  - developer inspects each non-trivial re-saved asset change => it is explained as an editor format migration, not a content change

- The game's own code, tools and tests
  - developer builds the game logic solution in release mode => it succeeds with no warnings treated as errors
  - developer runs the existing automated test suites => the same tests pass as before the upgrade; no test is removed, skipped or weakened
  - developer runs the existing in-editor test suites (edit and play mode) => the same tests pass as before the upgrade
  - the upgrade removes or obsoletes an engine capability the game used => the usage is migrated to the replacement with unchanged behaviour; the release notes' list of removed and deprecated capabilities has been checked against the game's own code and the result (affected or not affected) is recorded

- Dependencies
  - developer opens the package list => every package resolves with no missing-dependency, incompatible-version, or conflict error
  - a package version is changed => it is the version the 6000.7.1f1 editor requires or recommends for itself, and the reason is stated; packages that need no change stay as they are
  - a third-party package fetched from a source repository (the editor-control package, the async library, the dependency-injection library) fails to compile or behave on 6000.7.1f1 => the failure is reported with options before any workaround is applied

- Player experience in the editor
  - player starts the game from the main menu, selects a country and plays several turns => the game behaves exactly as before: same map rendering, same province selection, same panels and tooltips, same translated texts in both languages
  - player opens each window and panel that exists in the game => layout, colours, fonts, icons and spacing look the same as before the upgrade; any visual difference caused by the editor's changed style-priority rules is resolved so the old look is kept
  - player saves and reloads a game => the saved game restores identically
  - developer enters play mode with the render pipeline's global settings present in the project => the editor stays open and the game runs (the release lists a known editor-closing issue in this area; it must not occur here)
  - developer runs the scripted in-editor play-through used for agent verification => it completes with the same outcome as before the upgrade

- Web build
  - developer produces a web release build with the project's existing release build profile => the build completes without errors and the payload keeps its configured compression
  - player loads the web build in a browser and plays a few turns => the game starts, renders, and responds to input as in the editor
  - player saves, reloads the browser page and continues => the saved game is still there
  - developer compares the web build's download size with the previous version's => any growth beyond a few percent is called out with its cause

- Automated builds and quality gates
  - the automated build and deploy workflows run after the pin changes => they select 6000.7.1f1 automatically and complete; a build environment image for 6000.7.1f1 with web support is published (verified available on 2026-12-20)
  - the pull request quality gates run => they pass with no change in what they check

- Release evidence and risk
  - developer reads the task record => it states which official source confirmed the release, its date and revision, and which eight known issues the release lists
  - one of the release's known issues is relevant to this project => it is checked explicitly and the outcome is recorded; issues that cannot apply to the project (for example, a different scripting setup, an unused layout feature, or another operating system) are named as not applicable
  - developer finds a regression that cannot be fixed within this task => it is reported with the options (workaround, wait for a patch release, stay on the previous version) and not silently worked around

## Success Criteria

- A developer can clone the project, open it in the 6000.7.1f1 editor and reach the main menu with zero console errors, and with no manual steps beyond the editor's normal first import.
- 100% of the automated and in-editor tests that passed before the upgrade pass after it; 0 tests are removed, skipped or weakened.
- A full play-through of the scripted verification flow, plus a manual session of at least 10 turns in both languages, shows 0 visual or behavioural differences from the previous version that are not explicitly accepted in the task record.
- The web release build completes in the automated pipeline on the first run after the pin changes, and its size is within 5% of the previous version's build or the growth is explained.
- After the change, 0 places in the project's documentation and instructions name an outdated editor version as the current one.
- Every item from the release's published known-issue list and removed/deprecated capability list has a recorded verdict (affected / not affected) within the task.

## Out of Scope

- Adopting new engine features from the release (for example, the new design-tool package added to the release, new shader-graph nodes, platform settings for other operating systems).
- Moving to a different render pipeline, input system, scripting backend or language level, or any other engine-level migration beyond what the release strictly requires.
- Upgrading third-party packages for their own sake; they stay on their current versions unless the new editor forces a change.
- Gameplay, content, balance, user-interface or localization changes.
- Performance optimisation, apart from reporting a regression the upgrade itself causes.
- Re-testing every limitation noted for earlier editor versions beyond the ones the project's notes currently present as true for the current version.
- Support for building on platforms the project does not already target.
- Keeping the project openable on 6000.6.2f1 afterwards; this is a one-way move of the pinned version.

## Ambiguities

- [NEEDS CLARIFICATION: Q1 (Scope) — Should the packages that the 6000.7.1f1 editor ships or recommends as its own (input system, render pipeline, test framework, timeline, uGUI, the IDE integrations, the project-auditor rules) be bumped to the versions the editor resolves on first open, as the previous editor upgrade did? Assumed: yes, only those the editor resolves or requires, with each change and its reason stated; third-party source-fetched packages stay unchanged unless incompatible.]
- [NEEDS CLARIFICATION: Q2 (Scope) — Is a full web release build in the automated pipeline (manual dispatch, long running) a required gate of this task, or is a local editor web build plus a browser smoke test sufficient? Assumed: required if the coordinator can trigger it; otherwise local web build + smoke test, with the pipeline run left as a stated follow-up.]
- [NEEDS CLARIFICATION: Q3 (Scope) — Should previously documented version-specific limitations (button click event reliability, missing flex gap, missing calc() support) be re-tested and the notes updated on 6000.7.1f1? Assumed: no — notes naming an older version are left as dated history; only statements claiming to describe the current version are corrected or re-checked.]
- [NEEDS CLARIFICATION: Q4 (Tech) — The previous baseline version 6000.6.2f1 is not installed on this machine (only 6000.6.8f1 and the target 6000.7.1f1 are). Is comparing console warnings and visuals against 6000.6.8f1 (or against the committed baseline plus recorded screenshots) acceptable as the "before" reference? Assumed: yes.]
- [NEEDS CLARIFICATION: Q5 (Scope) — The release is 3 days old (first patch of the 6.7 line, released 2026-12-17) and lists 8 known issues; the official release page does not label its support tier, while the 6.7 upgrade guide calls the line long-term support. Proceed on 6000.7.1f1 exactly as requested, as assumed, or wait for a later patch?]
