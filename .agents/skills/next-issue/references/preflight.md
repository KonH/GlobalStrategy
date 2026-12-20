## 1. Preflight (fail loudly)

1. `bb status --json`: record `PROJECT` (GlobalStrategy `proj_7jet853b2i`) and coordinator thread ID = `BB_THREAD_ID`.
2. `get_workspace`: URL must be `https://linear.app/hidden-council`.
3. `get_user` with `{"query":"me"}`: record `OPERATOR` = `id`.
4. `get_team` with `{"query":"HID"}`: record `TEAM` = `id`.
5. `list_issue_statuses` with `{"team": TEAM}`: resolve `TODO` and `IN_PROGRESS` as the status IDs whose names are exactly `Todo` and `In Progress`. Stop if either is missing.
6. `gh auth status`: active account must be the operator. Do not create or replace credentials.
7. Set `bb thread update --self --title "next-issue coordinator"` **before** listing. Then `bb thread list --project <PROJECT> --include-hidden --json` (page with `--limit 200 --offset <n>` until exhausted). Exclude self; only exact-title coordinators in this project count. Another non-archived coordinator owns the run unless its owned issue ledgers (§5) are all `settled`. Missing ledger means ownership is unresolved; stop. `starting` counts as owning. Repeat this check immediately before a fresh claim or recovery handoff. Concurrent launches may both stop; this is a conservative guard, not an atomic lock.
8. Stop for a known competing writer on this issue.

On every clean no-claim exit (including no eligible issue or competing launch), or settled exit, release the marker with `bb thread update --self --title "next-issue stopped"` only after confirming no owned writer or pending gate. Keep the marker while a gate is pending. An interrupted coordinator with no ledger remains unresolved: the operator must confirm it is idle, queue/retry-free and has no owned work, then explicitly relinquish it by renaming or archiving it. Do not automatically reclaim that marker. If self already has an active issue ledger, resume that issue; a different requested issue stops.

## 2. Select

Input parsing (exact):
- `HID-N`: `^HID-[0-9]+$`.
- URL: parse as an absolute URL; require origin exactly `https://linear.app` (no credentials) and pathname `^/hidden-council/issue/(HID-[0-9]+)(?:/[^/?#]+)?/?$`. Take group 1; ignore query parameters and fragment only after validating origin/path. This accepts a trailing slash, with or without the issue slug.
- Anything else: stop.

Given input: `get_issue` with `{"id":"HID-N","fields":["id","uuid","title","status","statusType","assigneeId","priority","gitBranchName","url","teamId","createdAt"]}`. Stop unless `teamId == TEAM`.

No input: `list_issues` with `{"team":"<TEAM id>","state":"<TODO id>","limit":250,"orderBy":"createdAt","fields":["id","uuid","title","status","assigneeId","priority","createdAt","gitBranchName","url","teamId"]}`. Substitute the exact resolved IDs, not names/keys. Follow `cursor` while `hasNextPage`; stop if a required next cursor is missing.

Eligible: `teamId == TEAM`, `status` equals the `Todo` name and `assigneeId` is null or `OPERATOR`. Compare IDs, never assignee names. Anyone else's issue is excluded. Given input uses the same checks; only explicit recovery or ledger-backed resume may use `In Progress` assigned to `OPERATOR`. Other statuses stop.

Order: `priority.value` 1, 2, 3, 4 (Urgent, High, Medium, Low), then 0. Inside a group: oldest `createdAt` first, then the smaller numeric part of the identifier.

Nothing eligible: report "no eligible Todo issues" and stop.

## 3. Provenance and decision (before any write)

Let `B` = `gitBranchName`, `N` = issue number.

Gather:
- PR: `gh pr list --repo KonH/GlobalStrategy --head B --state all --json number,state,url,baseRefName,mergedAt`.
- Remote: `git ls-remote --heads origin B`. Local: `git branch --list B`.
- Environments: `bb environment list --project <PROJECT> --json`. Resolve candidates from the ledger and stage threads' `environment.id` via `bb thread show <tid> --json`, as well as entries with `branchName == B`. Metadata can be stale: verify `git -C <path> branch --show-current` and `git worktree list --porcelain`; do not miss a worktree just because BB's `branchName` differs.
- Ledger: `$BB_THREAD_STORAGE/next-issue/HID-N/ledger.json` (schema in §5).
- Stage threads: `bb thread list --project <PROJECT> --include-hidden --include-archived --json` (page fully), matched by exact stage title (`next-issue HID-N spec`, `... spec review`, `... plan`, `... plan review`, `... implement`, `... code review`), ledger thread IDs, parent coordinator and environment ID. Inspect matches with `bb thread show <tid> --json`; check queue/retries as for writer replacement (§4). An idle thread alone does not prove safe ownership transfer.

Decide:

A valid ledger below belongs to this coordinator, or was explicitly restored through the handoff procedure. A reusable environment alone never supplies provenance. For a selected Todo with existing work, do not fall through to a fresh claim.

| Situation | Action |
|---|---|
| Any PR for `B` (open, closed, merged) | Stop; report its URL. |
| Active writer or unsettled reviewer on this issue | Stop; report it. |
| Linear `In Progress` assigned to another user | Stop. |
| Same coordinator's ledger matches issue UUID, TEAM, OPERATOR and `B`; reusable environment; issue is Todo or In Progress assigned to OPERATOR (or unassigned Todo) | Routine resume (§4), preserving approved gates. Re-claim only if Todo. No extra confirmation. |
| Valid ledger, remote `B`, no reusable environment | Resume from `--base-branch origin/B`; never from `main`. Verify recorded stage commits are present before continuing. |
| Fresh Todo, unassigned or assigned to OPERATOR, no PR/branch/environment/stage/ledger | Fresh claim (§4), worktree from `main`. |
| Prior coordinator lost; `recover` given; issue In Progress assigned to OPERATOR; prior owner/stages cannot write | Explicit handoff: restore prior ledger and gate evidence as below, then reuse its environment or remote `origin/B`. |
| `recover` given; In Progress assigned to OPERATOR; no branch/environment/stage/ledger or other work exists | Recover the claim only: record reason, start spec from `main`, all gates pending. |
| Branch, environment, stage or other existing work without a valid prior ledger; mismatched identity; any other case | Stop; report missing provenance. `recover` does not waive stage/gate evidence. |

Explicit recovery never runs on an issue assigned to someone else, or if another active writer exists.

Normal resume stays in the **same coordinator thread**, using its ledger path (§5), including while waiting at gates. If that coordinator is lost, explicit `recover` must identify the prior coordinator and restore its `next-issue/HID-N/ledger.json` from its BB thread storage (on this host: `<bb status dataDir>/thread-storage/<prior-thread-id>/next-issue/HID-N/ledger.json`). Read only that known path, not a storage-wide scan. Verify issue identity, stage parent/environment/commits and approvals against the prior coordinator's `bb thread log <id> --all`; copy the ledger into the new coordinator's §5 path, preserve gate decisions and record the handoff. Prior owner must be archived and unable to write, with no queue/retry; otherwise stop. If the prior ledger or approval evidence is unavailable for existing work, stop and request an explicit handoff with evidence. Artifacts, branch existence and `recover` alone never approve a stage.
