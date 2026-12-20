# next-issue: operator setup and cutover

Recommended entry point for issue work. Takes a Linear issue in the `Hidden-council` (HID) team, runs BB stage threads in one worktree, and ends in one GitHub PR (`Fixes HID-N`). Workflow: `.agents/skills/next-issue/SKILL.md`.

```mermaid
flowchart LR
  A[next-issue] --> B[Select Todo: P1-4, then P0; oldest, then id]
  B --> C[Provenance: PR, branch, BB env, threads, ledger]
  C --> D[Claim: In Progress + assignee, re-read]
  D --> E[Spec + review] --> G1{Operator gate}
  G1 --> F[Plan + review] --> G2{Operator gate}
  G2 --> H[Implement + code review] --> G3{Operator gate}
  G3 --> I[PR: Fixes HID-N]
  I --> J[Linear native: PR merged to target branch → Done]
```

## Prerequisites

- **BB:** project `GlobalStrategy`, worktree environment provider. Stage threads share one worktree per issue.
- **Linear:** BB `linear` connection to workspace `hidden-council`. Verify with `bb mcp-gateway call linear__get_workspace --json`, which should return `https://linear.app/hidden-council`.
- **GitHub:** existing `gh` auth is sufficient. Check it with `gh auth status`; the active account must be the operator. No new credentials are needed. Do not store tokens in the repo, skills, or prompts.
- **Linear GitHub App, repo-scoped:** in Linear's GitHub integration, authorize only `KonH/GlobalStrategy`, not all repositories.

## Linear native settings

Per the Linear GitHub docs (<https://linear.app/docs/github#workflow-automation>), set in **Team settings > Issues > Rules > Pull request and commit automations** for team `Hidden-council`:

- Default: PR opened → `In Progress`; PR merged → `Done`.
- Optional: PR opened → `In Review`. The skill does not depend on this choice.

Merge → `Done` is the only completion signal. The skill never sets `Done`.

**Target branch:** Linear supports target-branch rules generally. This workflow sets PRs to `main` as workflow policy. It is not a restriction of the Linear app. Keep `main` as the target so merge → `Done` fires for this flow.

**Public repo:** `KonH/GlobalStrategy` is public. In the GitHub integration settings, disable public Linear description linkbacks before using it for private issue content.

**PR contents:** follow the shared PR protocol: `Fixes HID-N`, `## Summary` with 2–4 diff-based bullets, and `## Test plan` with a validation checklist. The title is also written from the full diff. Do not copy issue descriptions or comments into PRs or commits. Stage prompts may include the requirements a stage needs.

## Running

```
next-issue                 # take the top eligible Todo
next-issue HID-N           # take a specific issue (or pass its Linear URL)
next-issue HID-N recover   # explicit same-operator recovery of an In Progress issue
```

Run one coordinator at a time; resume in that same thread. It resolves the project, sets the exact title `next-issue coordinator`, then checks other exact-title coordinators in that project, excluding itself. Repeat just before claim/handoff. Missing ownership evidence blocks; concurrent launches may both stop. Gates (spec, plan, code review) wait for the operator's reply in the coordinator thread.

On a clean no-claim or settled exit, the coordinator renames itself `next-issue stopped` after confirming no owned writer or pending gate. Interrupted owners without a ledger require the operator to confirm idle status, empty queue/retries and no owned work, then explicitly rename or archive them. Pending gates retain ownership.

Selection uses the resolved team and Todo status IDs in `list_issues`, with full pagination. Todo issues may be unassigned or assigned to the operator; recheck team, identity, status and assignment before claiming. Sort `priority.value`: 1 (Urgent), 2, 3, 4, then 0 (No priority). Within a group, oldest first, then numeric identifier. Issues assigned to someone else are skipped. Linear browser links accept an optional slug, trailing slash and query/fragment after origin/path validation.

Stage writers validate and commit locally. No early pushes. When a provider cannot invoke a repo command, read its procedure directly and retain its requirements. Mandatory Release builds after `src/` changes use `/dotnet-build Release`, the skill, or the documented equivalent `dotnet build src/GlobalStrategy.Core.sln -c Release > .tmp/dotnet-build.log 2>&1`; inspect exit status/log and stop on failure.

Only the coordinator publishes after approved gates, from the ledger's worktree cwd and actual Git branch. Stage parent IDs, ledger and environment must agree (including recorded handoffs). Use the project PR workflow; when its shared adapter is unavailable, `git` + `gh` perform the same full-range review, PR protocol, push, create and verification described in the skill. Cross-provider review remains mandatory.

Ledger: `$BB_THREAD_STORAGE/next-issue/HID-N/ledger.json`. Normal resume reuses that ledger and environment; stage thread environments plus the actual Git branch take precedence over stale BB branch metadata. For remote-only recovery with valid evidence, use the explicit `--base-branch origin/B` ref, never `main`.

If the coordinator is lost, `recover` requires an explicit handoff from an archived prior owner with empty queue/retries. Restore the prior ledger from its known BB thread-storage path into the new coordinator's ledger path and verify the recorded stage commits and operator gate replies; preserve approval references. Missing ledger or approval evidence for existing work means stop and request the evidence. A claimed `In Progress` issue assigned to the operator with **no work at all** may explicitly recover from spec with all gates pending. Recovery never treats existing artifacts as approved stages. Queue checks use `bb thread queue list <id> --json`, or `thread.queuedMessageCount` from `bb thread show <id> --json` if queue-list is unavailable.

Delivery failures: one resumed attempt on the same provider, then the next capable model in the stage's fallback order. The reviewer stays on a different provider from the writer. Separately, at most 3 fix attempts on one issue.

## Cutover from the label-driven automation

The legacy automation is kept but is no longer the recommended entry point. Its wrappers, all label-driven on GitHub, are:

| Wrapper | Runs | Opt-in label |
|---|---|---|
| `scripts/automation/claude/handle_issues.{py,sh,ps1}` | Claude provider | `claude` |
| `scripts/automation/codex/handle_issues.{py,sh,ps1}` | Codex provider | `codex` |
| `scripts/automation/cursor/handle_issues.{py,sh,ps1}` | Cursor provider | `cursor` |
| `scripts/automation/handle_issues_auto.{py,sh,ps1}` | Dispatcher: routes `auto-ai` items to a provider | `auto-ai` |

Each can be scheduled on any host: cron, Windows Task Scheduler, launchd, or a BB schedule. Ralph (`scripts/automation/{claude,codex}/ralph.*`) is a separate standalone tool. This cutover does not touch it.

Before the first `next-issue` run:

1. **Stop scheduled wrappers.** On every host you use, check Task Scheduler, cron/launchd, and BB schedules (`bb-global-skills:automations`) for any entry that runs one of the wrappers above. Disable each one found. Do not assume a host is clean from an earlier check.
2. **Clear GitHub label state.** Look for open items with `claude`, `codex`, `cursor`, `auto-ai`, or `ai-in-progress` labels (`gh issue list --repo KonH/GlobalStrategy --label <label> --state open`). Finish or park them so nothing is half-run when the wrappers stop.
3. **Run one issue end to end.** Verify the PR base is `main`, the body has `Fixes HID-N`, and Linear moves the issue on PR open and merge.

This is operator setup, not a per-run dependency on retired or unrelated schedules. A known competing writer on the selected issue still blocks the run.

Rollback: re-enable the scheduled entries. The legacy wrappers, their source, and their tests are unchanged.

## Known limits

- **No atomic claim.** Linear has no compare-and-set. The skill re-reads right after claiming; singleton checks are conservative and concurrent launches may both stop.
- **No automatic reclaim.** Use same-coordinator resume or explicit `recover` with the evidence above. Existing work without its ledger blocks recovery.
- **Legacy tests:** `python -m unittest discover -s scripts/automation -t . -p "test_*.py"`.
