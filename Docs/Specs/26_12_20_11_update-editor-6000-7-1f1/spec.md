# Spec: Update to Editor 6000.7.1f1

## Feature Intent

As a developer working on the game, I want the project pinned to and working on editor release 6000.7.1f1 exactly, moving up from 6000.6.2f1, so that everyone develops and builds on the same current release without the game's behaviour or look changing.

Release evidence: the [official release page for 6000.7.1f1](https://unity.com/releases/editor/whats-new/6000.7.1f1) states "Released on Dec 17, 2026", revision d6f3d73be958, and lists the known issues. Upgrade guidance: [official 6.7 upgrade guide](https://docs.unity3d.com/6000.7/Documentation/Manual/UpgradeGuideUnity67.html). The same revision is installed locally and opened by the operator, so availability is confirmed.

## Acceptance Criteria

Legend: `Precondition => Action => Outcome`, grouped under a shared precondition.

- The upgrade edits the editor already produced when the operator opened the project on the target release
  - implementer takes those edits as the input => they are carried over as they are, including every package version change the editor generated; nothing is re-derived and no further package is upgraded
  - implementer reviews the carried-over edits => only changes caused by the migration remain; unrelated local edits in the operator's working copy are left behind, and the operator's working copy itself is not altered
  - a third-party package fetched from a source repository stays on its pinned commit => it is unchanged; if it fails on the new release, the failure is reported with options before any workaround
  - the new release needs a small adjustment in the game's own code or tool scripts => it is made with unchanged behaviour and listed in the task record

- The project is pinned to the target release
  - developer reads the recorded editor version => it states 6000.7.1f1 with revision d6f3d73be958, and no other version
  - developer opens the project in the 6000.7.1f1 editor => it opens without a version prompt and the first import and compilation finish with zero errors in the console
  - developer reads the project documentation and contributor instructions => every statement of the editor version the project currently uses names 6000.7.1f1
  - a note names an older editor version as the place a limitation was observed => it is kept as dated history and not rewritten

- The game's own logic and tests
  - developer builds the game logic solution in release mode => it succeeds; warnings remain treated as errors
  - developer runs the existing automated test suites => they pass; no test is removed, skipped or weakened

- The game in the editor
  - developer runs both existing scripted play flows (start a new game and reach the map; load a saved game and reach the map) => both complete successfully
  - developer plays a bounded manual session in English and in Russian that covers: main menu and settings, map and top-level HUD, selecting a country and a province, one tooltip, saving then loading a game, and ten turns => each step works with correct text, icons and layout in both languages
  - developer runs a short check of the interface styling affected by the release's changed style-priority rule => the screens visited above look as designed; any difference caused by the rule is fixed so the intended look is kept
  - developer enters play mode with the render pipeline's global settings present => the editor stays open and the game runs

- The browser build
  - developer produces a web release build locally with the project's existing release build profile => it completes without errors and keeps its configured compression
  - developer loads the build in a browser and plays a few turns => it starts, renders and responds to input
  - developer saves, reloads the page and continues => the saved game is still there

- Known issues and release risk
  - developer reads the release page's known-issue list once => the issues that could touch this project (the editor closing on play mode when the render pipeline's global settings are referenced, and any affecting the web build) are checked and the result recorded; the rest are listed as not applicable in one line each
  - a regression cannot be fixed within this task => it is reported with options (workaround, wait for a patch release, stay on the previous version), not silently worked around

## Success Criteria

- A developer can open the project in the 6000.7.1f1 editor and reach the main menu with zero console errors and no manual steps beyond the editor's normal first import.
- 100% of the existing automated tests pass, and both scripted play flows complete.
- The bounded English and Russian session, including ten turns and a save-and-load, finishes with 0 blocking defects.
- The local web build completes and plays through the same session in a browser, including a save that survives a page reload.
- 0 places in the project's documentation and instructions name an outdated editor version as the current one.

## Out of Scope

- Any package upgrade other than the changes the editor already generated.
- Building, deploying or publishing through the automated pipelines.
- Before-and-after comparisons of warnings, visuals or build size against the previous version.
- Adopting new features from the release, or any engine-level migration beyond what the release requires.
- Gameplay, content, balance, user-interface or localization changes.
- Re-testing limitations documented for earlier editor versions.
- Keeping the project openable on 6000.6.2f1.
- Copying anything from the operator's working copy during this spec stage.
