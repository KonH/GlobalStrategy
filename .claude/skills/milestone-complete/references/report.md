## Step 1–3: Generate the report

Runs `scripts/milestones/generate_milestone_report.py`, which:

- Resolves the date range: `end_date` = today; `start_date` = the day after the
  previous milestone's `end_date` (read from its `summary.md`), or the repo's first
  commit date if no previous milestone exists.
- Writes `stats_code.md` — LoC + file count for `.cs`, `.py`, `.sh`, `.ps1`,
  `.prefab`, `.unity` (Unity's actual scene extension), `.asset`, `.json`, `.md`
  (via `git ls-files`, so untracked/ignored files never skew the count), diffed
  against the previous milestone's numbers.
- Writes `stats_dev.md` — every spec whose `Docs/Specs/<YY_MM_DD_HH>_<name>/`
  timestamp falls in the date range, its `usage.csv` rows aggregated into one table,
  plus meta stats (specs count, provider/model share, min/max/avg spec/plan size in
  tokens, avg cost per stage, total cost/tokens), diffed against the previous
  milestone's numbers.
- Writes `summary.md` — `# <major>. <name>` header, the date range with duration,
  and a `## Dev Notes` section with short insight bullets pulled from both stats
  files.

Each generated file also carries a hidden `<!-- milestone-meta: {...} -->` /
`<!-- milestone-stats-code: {...} -->` / `<!-- milestone-stats-dev: {...} -->`
HTML-comment JSON block — this is how the *next* milestone run finds this one's exact
prior numbers without re-parsing markdown tables, and how later steps find this
milestone's exact `start_date`/`end_date`. Don't strip these comments when editing a
generated file by hand.

1. Run, in a single Bash call (no `cd`, matching this repo's shell rule):

   ```
   python3 scripts/milestones/generate_milestone_report.py
   ```

   Useful overrides (rarely needed — defaults cover the normal case):
   - `--major X` / `--name "..."` — force the milestone identity instead of reading
     it from `ProjectSettings.asset` / `MainMenu.unity`.
   - `--start-date YYYY-MM-DD` / `--end-date YYYY-MM-DD` — force the date range.
   - `--out <path>` — force the output directory.

2. Read the three generated files and present the `summary.md` content (and anything
   notable from the two stats files) to the user. Do not commit them yet — that
   happens, deliberately, as its own approved step (11) further down.
3. Ask the user whether to continue into closing the milestone out now, or stop here
   with just the report. If they stop, the checklist is left mid-way on purpose —
   this is a valid resume point.
