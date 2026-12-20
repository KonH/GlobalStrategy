## Steps 12–18: Cut the release, roll the version, clean up branches

12. **Checkpoint — confirm before any GitHub-visible action.** Show the user the
    exact plan: the version number to release, the tag/release name, the
    `releases/<version>` branch name, and the finalized Release Notes text. Wait for
    explicit go-ahead before continuing — creating a release and pushing a branch are
    public, hard-to-reverse actions per `.claude/rules/workflow.md`.
13. **Cut the release**, once confirmed. Version number = the current full
    `bundleVersion` (`X.YYY`) read from `ProjectSettings/ProjectSettings.asset` — this
    pins the exact commit being released, unlike the milestone's bare major version.
    - Confirm `git status` is clean and the current commit already exists on `origin`
      (e.g. `git log origin/main..HEAD` is empty) — `gh release create` needs the
      commit to be reachable on GitHub already. If it isn't pushed, stop and tell the
      user to push first rather than guessing at what to push.
    - `git branch releases/<X.YYY>` at the current commit, then `git push origin
      releases/<X.YYY>`.
    - `gh release create v<X.YYY> --target releases/<X.YYY> --title "<major>. <name>"
      --notes "<Release Notes bullets from step 6>"`.
    - Report the release URL (`gh release create` prints it) back to the user.
14. **Ask for the next milestone's name.** The major version is about to increment,
    which per `Docs/Constitution.md` and the `commit` skill convention also gets a fresh
    `_versionName`. Ask the user what to call it.
15. **Checkpoint — confirm the version transition** before editing anything: old
    `<major>.<name>` → new `<major+1>.0`, `<new name>`. Wait for explicit go-ahead.
16. **Bump the version**, once confirmed:
    - `Read` `ProjectSettings/ProjectSettings.asset`, parse `X` and `YYY` from
      `bundleVersion: X.YYY`, then `Edit` it to `  bundleVersion: {X+1}.0` (major
      +1, minor reset to `0` — this is the one place `X` is allowed to change; see
      `.claude/skills/commit/SKILL.md`).
    - `Edit` `Assets/Configs/game_settings.json`'s top-level `"version"` field to the
      same `"{X+1}.0"` (the main-menu label reads this, not `Application.version` —
      see `.claude/skills/commit/SKILL.md`).
    - `Edit` `Assets/Scenes/MainMenu.unity`'s `_versionName:` line to the new name.
    - Stage all three files (`git add`) and commit them **directly on `main`** (same
      branch-switch procedure as step 11, if not already there) — do not route this
      through the `commit`/`cc:commit` skill: that skill (a) always branches off the
      default branch first, which would strand this bump on a throwaway feature
      branch instead of starting the milestone on `main`, and (b) always bumps `YYY`
      by 1, which would fight the reset to `0` just made.
      Commit message: short imperative subject (e.g. `Start milestone {X+1}. {name}`),
      no bullet-point file dump, trailer `Co-Authored-By: <model in use>
      <noreply@anthropic.com>` per the repo's usual commit-message rules.
    - Leave the commit unpushed, same as the normal commit flow — pushing is the
      user's call.
17. **Clean up merged branches.** Checkpoint — confirm before deleting anything;
    deleting branches is hard-to-reverse per `.claude/rules/workflow.md`, and this is
    a separate confirmation from steps 12/15, not covered by either of them.
    - `git fetch --prune origin` first, so stale remote-tracking refs don't produce
      false positives or false negatives.
    - List candidates: `git branch --merged main` for local branches already merged
      into `main`, and `git branch -r --merged main` for remote branches on `origin`.
      Ancestry-based `--merged` catches a branch whether it landed via a GitHub PR or
      a manual/direct merge (like this repo's own commits land, per the `commit` skill) — it
      doesn't need to distinguish the two, and this repo's PRs merge with a real merge
      commit rather than squashing, so ancestry checks correctly catch PR-merged
      branches too.
    - Exclude protected branches from both lists: `main`/`origin/main`, the branch
      currently checked out, anything under `releases/` (those are intentionally kept,
      cut in step 13), and `origin/HEAD`.
    - Present the resulting candidate list (local names and remote names, deduplicated,
      noting branches present on both) to the user and wait for explicit go-ahead.
    - Once confirmed, delete: `git branch -d <name>` for each local branch (plain
      `-d`, not `-D` — it refuses anything not actually merged, which is the safety
      net if the candidate list was somehow stale by the time deletion runs), and
      `git push origin --delete <name>` for each remote branch.
    - Report which branches were deleted, and note (don't fail the step over) any that
      were already gone or failed to delete.
18. Report a short summary of everything done: report location, tech/player post
    locations (this repo — including both `players_post.en.txt` and
    `players_post.ru.txt` — and the live blog URL/slug), release URL, release
    branch, the new milestone identity, and the branches deleted in step 17. Tick off
    the final checklist box.

## Notes

- Report generation is pure stdlib Python (mirrors `scripts/stats/`'s
  no-third-party-deps convention) — no LLM calls, safe to re-run.
- If `Docs/Milestones/` has no prior entries yet (first-ever run), both stats files
  clearly say so instead of fabricating a comparison — that's expected, not a bug.
- A spec with no `usage.csv` (shouldn't happen post-`spec-dev-stats`, but possible for
  a brand-new spec mid-session) is silently skipped in `stats_dev.md`'s aggregation.
- For iterating on the *upcoming* milestone's WebGL build without touching the public
  listing, use the separate **Deploy Unity Play (DEV)** GitHub Actions workflow
  (`.github/workflows/deploy-unity-play-dev.yml`, manual `workflow_dispatch`) — this
  skill does not trigger it automatically.
- `checklist.md` is scratch state for resuming a close-out, not a generated-report
  artifact like the `stats_*`/`summary` files — it's fine (expected, even) for it to
  carry all-checked boxes once the milestone is fully closed; no need to delete it.
- The README's `## Milestones` section is **additive only** — each run prepends one
  new entry and never edits, reorders, or removes an earlier one. It is the repo's
  running player-facing changelog; the full write-ups stay under `Docs/Milestones/`.
- `## The Game (briefly)` is a living summary, not a per-milestone log — it should
  always read as an accurate snapshot of the game *today*, so update/replace its
  bullets in place rather than appending to them.
- The site's `BlogPostView.vue` already has a built-in image lightbox (a
  hover-visible expand button on every post image opens a fullscreen, blurred-
  backdrop view; closes via the × button, the backdrop, or the image itself) and
  bordered/centered table styling. New posts get both automatically — no need to
  reimplement either.
- `generateBlog.ts`'s excerpt generator strips markdown image/link syntax and raw
  HTML tags (fixed after a post that opened with a bare `<img>` leaked its literal
  tag text into the blog-list excerpt) — safe to open a post with an image again.
- This repo's own automation (or another concurrent session) can commit to the
  *same* working tree while a close-out is in progress, in either repo. Before
  committing anything in step 11 or 16, run `git status` and check for unrelated
  staged/unstaged changes that aren't yours; stage by explicit pathspec (`git add
  <specific paths>`, verified with `git diff --stat` before committing) rather
  than `git add -A`/`git commit -a`, so unrelated concurrent work doesn't get
  swept into the milestone commit.
