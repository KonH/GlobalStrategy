---
name: milestone-complete
description: Generate a milestone-completion report (summary.md, stats_code.md, stats_dev.md) under Docs/Milestones/<zero-padded-major>_<version-name>/, comparing code LoC and Docs/Specs/*/usage.csv dev stats against the previous milestone, then (with the user's sign-off) write Release Notes, draft a tech blog post and an English + Russian player-facing announcement, update this repo's README.md with a player-facing Milestones entry and a refreshed Game-features summary, cut a GitHub release + releases/<version> branch, roll the project version over to the next milestone, and (after a separate confirmation) delete branches already merged into main, local and remote. Tracks progress in the milestone dir's checklist.md so a run can be resumed. Load when the user asks to close out, wrap up, or report on a project milestone/version.
---

# Milestone Complete

Produces a point-in-time report of everything shipped in the current major-version
milestone: codebase size (LoC per tracked extension) and development cost/effort
(aggregated from every spec's `usage.csv`, see `Docs/Specs/26_07_22_17_spec-dev-stats/`),
each compared against the previous milestone if one exists. It then walks the user
through actually closing the milestone out: Release Notes, a tech blog post, an
English + Russian player-facing announcement, this repo's own `README.md` (a new
player-facing `## Milestones` entry plus a refreshed `## The Game (briefly)`
section), a GitHub release, a `releases/<version>` branch, the version bump that
starts the next milestone, and — as its own confirmed step — deleting branches
already merged into `main` (via PR or manually), both local and remote.

Per `.claude/skills/commit/SKILL.md`, only a human decides when the milestone actually
turns over — this skill is that decision moment. It never bumps the major version or
renames `_versionName` without the user explicitly confirming the next milestone's
name first (step 15). Re-running the report before that confirmation simply
regenerates the current milestone's report with an updated end date.

This is a long, multi-session flow. **Step 0 makes it resumable** — always do that
first, and always check it first if the user asks to resume a milestone close-out
already in progress.

## Step 0: Checklist (before anything else)

1. Resolve the milestone identity the same way the report script does: major version
   (`bundleVersion`'s `X` in `X.YYY`, from `ProjectSettings/ProjectSettings.asset`) and
   version name (`_versionName` on `MainMenuDocument` in `Assets/Scenes/MainMenu.unity`),
   slugified. This gives the output dir `Docs/Milestones/<major>_<slug>/`, where
   `<major>` is zero-padded to 2 digits (`01`, `02`, ... `99`) so up to 99 milestones
   sort correctly by filename — e.g. `Docs/Milestones/01_world-domination/`. The major
   version itself stays unpadded everywhere else (summary header, checklist title,
   commit messages, etc.) — only the directory name is padded.
2. If `Docs/Milestones/<major>_<slug>/checklist.md` already exists (padded dir name,
   as above), this is a **resume** — read it, find the first unchecked step, tell the
   user where the last run left off, and continue from there instead of restarting.
   Don't re-run already-checked steps (e.g. don't regenerate a report that's already
   been reviewed, don't re-cut a release that's already checked off).
3. Otherwise, create the directory and write `checklist.md` with every step below
   (1 through 18) as an unchecked box, e.g.:

   ```markdown
   # Milestone Close-Out Checklist — <major>. <name>

   - [ ] 1. Generate report (summary.md, stats_code.md, stats_dev.md)
   - [ ] 2. Present report to user
   - [ ] 3. Decide: continue to close-out now, or stop after the report
   - [ ] 4. Review commit history in range
   - [ ] 5. Propose release-note bullets; get user's list
   - [ ] 6. Write ## Release Notes into summary.md
   - [ ] 7. Propose tech_post.md themes; get user's choice
   - [ ] 8. Propose players_post themes; get user's choice
   - [ ] 9. Draft tech_post.md, players_post.en.txt / players_post.ru.txt, and the README Milestones/Game-features updates
   - [ ] 10. Get user approval on all drafts (tech post, player posts, README updates)
   - [ ] 11. Commit milestone docs + README (this repo) + publish tech_post.md to the site
   - [ ] 12. Checkpoint: confirm release plan
   - [ ] 13. Cut the GitHub release + releases/<version> branch
   - [ ] 14. Ask for next milestone's name
   - [ ] 15. Checkpoint: confirm version transition
   - [ ] 16. Bump version, commit
   - [ ] 17. Checkpoint: confirm merged-branch cleanup list, then delete
   - [ ] 18. Report final summary
   ```

   `Edit` the box to `[x]` immediately after finishing each step — don't batch this at
   the end. A crashed/interrupted session should still leave an accurate checklist.
   Also **say** which step is starting/finishing as you go (a short status line, e.g.
   "Step 5/17: proposing release-note bullets…") — `checklist.md` is the resume state,
   not a substitute for telling the user where the flow currently is.

## Later steps (load on demand)

- Steps 1-3 (generate and present the report): `references/report.md`
- Steps 4-11 (release notes, write-ups, README, commit): `references/write-ups.md`
- Steps 12-18 (GitHub release, version roll, branch cleanup) and notes: `references/release.md`

Do not skip a step because it lives in a reference file. Tick `checklist.md` after each numbered step as Step 0 requires.
