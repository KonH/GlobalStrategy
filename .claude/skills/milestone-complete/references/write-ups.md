## Steps 4–11: Release Notes and the two write-ups

4. **Review what shipped.** Pull `start_date`/`end_date` from the `<!-- milestone-meta:
   {...} -->` comment at the end of `summary.md` (already read in step 2), then review
   the commit history for that range on the current branch:

   ```
   git log --pretty=format:"%h %s" --no-merges --since=<start_date> --until="<end_date> 23:59:59"
   ```

   Read through the subjects (and skim bodies for anything non-obvious) to understand
   what actually shipped — new systems, major fixes, cut features — not just the raw
   list. This review feeds steps 5, 7, and 8 below, so do it once and reuse it.

5. **Propose release-note bullets.** Draft up to 10 candidate bullets for the
   milestone's highlights, most important first, in plain user-facing language (not
   commit-message shorthand). Present them as a numbered list and ask the user to
   confirm, trim, reorder, or add to it — free-form reply, not a fixed menu (e.g.
   "keep 1, 3, 5; drop the rest; add: X").
6. **Write `## Release Notes`.** Once the user has settled the bullet list, `Edit`
   the milestone's `summary.md` to insert a `## Release Notes` section (the settled
   bullets) — insert it *before* the trailing `<!-- milestone-meta: {...} -->` line,
   after the existing `## Dev Notes` section. Do not touch or remove the hidden
   comment.
7. **Propose `tech_post.md` themes.** This is a technical blog post for the personal
   site (`../konh.github.io`, published under `src/content/blog/` — see its
   `EXAMPLE.md` for the exact post format, and skim a couple of real posts already in
   that directory for tone). Drawing on the commit review (step 4) and `stats_dev.md`,
   propose 2–4 possible angles (e.g. "architecture deep-dive on system X",
   "the AI-assisted dev-process story this milestone", "one flagship feature,
   spotlighted end-to-end") and ask the user which theme/accent to run with — and
   whether the milestone's timeline is better shown as a short table or a small inline
   diagram (see step 9's formatting notes). This is a discussion, not a menu; take a
   free-form reply.
8. **Propose players_post themes.** Same idea, for a short player-facing announcement
   (Discord/Steam/itch.io-style, not this repo's own docs), written in **both English
   and Russian** — this project ships real (not machine-translated) Russian for
   player-facing text, per the `localization` skill's convention. Propose 2–4 angles
   (e.g. "lead with the headline feature", "narrative/flavor framing", "plain
   patch-notes list") and ask which to run with — one theme choice covers both
   locales. Keep this pass light — it's a ≤1024-character post, not a spec.
   Bias toward *short*: an early milestone reads better calling itself an
   "iteration" in exploratory/research-prototype mode than dressing it up as a
   "working prototype" — honest framing over polish. Once `tech_post.md`'s URL
   is known (step 10), close the player post with both the play-demo link and
   the blog-post link inline in the text itself, not just in this repo's README.
9. **Draft all three documents, plus the README player-facing updates,** once themes
   are chosen. Save the milestone documents into `Docs/Milestones/<major>_<slug>/`
   (padded `<major>`, per step 0):
   - **`tech_post.md`** — already written in the site's exact blog format so it can
     be copied over with only a rename:
     - Line 1: `# <Post Title>`.
     - Line 2 (optional but recommended): `# tags: tag1, tag2, tag3`.
     - Everything after is the Markdown body: tech details in the chosen theme,
       dev/AI usage stats (pull the *key* figures out of `stats_dev.md` — specs
       count, total cost, provider/model share, notable avg-cost-per-stage — as a
       short table or a few sentences, don't dump the whole file), and a timeline of
       milestone highlights.
     - **Diagrams**: the site's blog renderer (`marked` → `v-html`, see
       `generateBlog.ts`/`BlogPostView.vue`) has no Mermaid support — a ```mermaid
       fence would render as inert text, not a picture. If a diagram or chart earns
       its place, author it as a **standalone `.svg` file** under
       `Docs/Milestones/<major>_<slug>/images/` — not inline in the Markdown body.
       Inline `<svg>` scales unpredictably against its surrounding container (it can
       render 2x+ too large if the diagram's own `viewBox` is narrower than the post
       column) and platforms like LinkedIn don't render embedded/inline SVG in link
       previews. Use a **fixed, self-contained palette** (a dark canvas with white
       blocks and one accent color reads well) rather than the site's `var(--*)` CSS
       tokens, since the file now stands alone outside the page's theme. Reference it
       from the post as `<img src="images/<name>.svg" style="max-width:100%;
       height:auto;display:block;margin:0 auto;" alt="...">`, wrapped in
       `<figure>`/`<figcaption>` where a caption helps — with a blank line before and
       after each `<figure>` block (blank lines *inside* it can break `marked`'s raw-
       HTML-block parsing). Load the `artifact-diagramming` skill for
       diagram-composition know-how (what makes a diagram worth including, how to
       keep it legible) — its CSS-token guidance doesn't apply here. Also export a
       `.png` backup at 2x density for platforms with poor SVG support, keeping the
       `.svg` as the editable source (see the rasterizing note just below). Sync both
       the `.svg` and `.png` into the site repo's `public/img/blog/<slug>/` and
       rewrite the post's `images/` paths to `/img/blog/<slug>/` when copying it over
       (a `sed` substitution on the copy is enough).
     - **Rasterizing SVG → PNG**: don't reach for browser screenshot/zoom automation
       for this — its viewport and region-coordinate behavior was unreliable across
       calls in practice (silent cropping, inconsistent scale, occasional blur from a
       viewport/content size mismatch). What works reliably: temporarily
       `npm install sharp --no-save` in the site repo, rasterize with a short one-off
       Node script (`sharp(svgPath, {density: 192}).resize({width: w*2}).png()
       .toFile(out)` — 192 is 2x the 96dpi baseline), then `npm uninstall sharp`.
       `git status -- package.json package-lock.json` should show nothing after —
       confirm that before moving on.
   - **`players_post.en.txt` and `players_post.ru.txt`** — plain text (no title/tags
     header — this isn't going into the site's blog pipeline), gameplay/feature
     framing per the chosen theme, light on tech detail. **Hard limit: 1024
     characters each.** Count the characters before presenting each; trim if over.
     Write the Russian version as a real, natural translation (idiomatic phrasing,
     correct terminology for in-game terms — check `Assets/Localization/ru.asset`
     for how existing terms are rendered) rather than a literal pass of the English
     text — see the `localization` skill for the project's translation conventions.
   - **README player-facing updates** — two edits to this repo's own `README.md`:
     - **`## Milestones`** section, placed immediately after `## Tech Stack` (before
       its trailing `---` separator) — create the section on the very first run if it
       doesn't exist yet. Prepend a new entry at the **top** (newest-first, this
       section only ever grows — never edit or reorder earlier entries):
       `### <major>. <name> — <end_date>` (end_date from this milestone's
       `<!-- milestone-meta: {...} -->` comment), followed by a short, concise bullet
       list of the milestone's player-facing highlights. Reuse the settled Release
       Notes bullets from steps 5/6 (trim to the handful that actually matter to a
       player rather than the full list) instead of drafting new copy from scratch —
       these bullets are already written in plain user-facing language.
     - **`## The Game (briefly)`** — review its existing bullets against what
       actually shipped (the commit-history review from step 4, plus anything else
       you know is now true of the game) and update it so it describes the
       *current, actual* feature set rather than a stale snapshot from an earlier
       milestone. Add bullets for major new systems, adjust or remove anything no
       longer accurate, and keep the section short and player-facing — it's the
       "briefly" summary, not an exhaustive feature list. Skip this edit silently if
       nothing has meaningfully changed since the section was last reviewed.
10. **Preview, then get approval.** Before asking for sign-off, let the user see
    `tech_post.md` rendered as it will actually appear, and the two `README.md`
    edits as a plain diff:
    - Pick the **unique slug filename** now (the filename becomes the URL slug) —
      list the existing files in `../konh.github.io/src/content/blog/` first and pick
      something that doesn't collide, e.g. based on the game's title and milestone
      name (the game's title is `Hidden Council`, per `deploy-unity-play.yml`'s
      default). Copy `tech_post.md` there under that name.
    - In `../konh.github.io`, run `npm run generate_blog` to regenerate
      `src/assets/blog.json` from the new file.
    - Start the dev server in the background: `npm run serve` (this repo's shell
      rule against `&`/backgrounding doesn't apply to the site repo — use the Bash
      tool's own `run_in_background`). Read its startup output for the actual local
      URL/port (defaults to `http://localhost:8080` but confirm from the log).
    - **Just show the link** — `http://localhost:<port>/blog/<slug>` — rather than
      trying to auto-open a browser; this is WSL, so there's no reliable way to pop a
      GUI browser window from here. Let the user open it themselves.
    - The dev server hot-reloads on `src/assets/blog.json` changes, so if the user
      asks for edits, just re-`Edit` `tech_post.md`, re-copy it over the site-repo
      copy, and re-run `npm run generate_blog` — no need to restart the server.
    - Present `players_post.en.txt` and `players_post.ru.txt` (each with its
      character count) alongside the link for approval — neither has a live preview,
      just show the text for both.
    - Present the proposed `README.md` diff (the new `## Milestones` entry and any
      `## The Game (briefly)` edits) in the same approval pass — a plain before/after
      diff is enough, no live rendering needed.
    - Incorporate any edits before moving on — all of this is about to be published
      or committed.
11. **Commit**, once approved:
    - In *this* repo: stage the milestone dir's files — `checklist.md`, `summary.md`,
      `stats_code.md`, `stats_dev.md`, `tech_post.md`, `players_post.en.txt`,
      `players_post.ru.txt` — plus `README.md`, and commit them **directly on `main`**
      (this repo's commits land on `main`, never a feature branch — switch there first
      if the close-out was run from elsewhere: `git fetch origin main`, `git checkout
      main`, `git pull --ff-only origin main`, carrying the milestone dir's untracked
      files across the switch, same as step 16's version bump below). Do not route
      this through the `commit`/`cc:commit` skill, which always branches off the
      default branch first. Message e.g. `Add {major}. {name} milestone report and
      release write-ups`.
    - Stop the `npm run serve` dev server started for the preview in step 10 — it's
      no longer needed and shouldn't be left holding a port/background task open.
    - In `../konh.github.io`: the post is already at `src/content/blog/<slug>.md`
      from the preview step above — if the user asked for edits during preview,
      make sure that copy matches the final approved text before continuing.
    - Run that repo's build + deploy step (`./deploy-github.sh` on macOS/Linux or
      `.\deploy-github.ps1` on Windows — both run `npm run build`, which regenerates
      `src/assets/blog.json` via `generate_blog`, then copy `dist/*` into the repo
      root).
    - Commit the new blog post plus the regenerated build artifacts **directly on
      the site repo's default branch (`master`)**. This intentionally bypasses that
      repo's own `CLAUDE.md` feature-branch convention — that convention is written
      for code changes; the user has asked for a direct commit for this specific
      content-only publish step. Still confirm with the user before pushing if
      anything about the diff looks unexpected (stray build output, unrelated
      changes already sitting in that working tree, etc.).
