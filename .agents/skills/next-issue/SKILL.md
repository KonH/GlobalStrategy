---
name: next-issue
description: Take the next eligible Linear Todo issue in the Hidden-council (HID) team, or the HID-N / Linear URL given, and drive it through BB stage threads in one worktree to a GitHub PR for KonH/GlobalStrategy. Use for `next-issue`, `next-issue HID-N`, or `next-issue HID-N recover`.
---

# Next Issue

Linear issue → BB stage threads in one managed worktree → one GitHub PR (`Fixes HID-N`). Done is set by Linear's native GitHub automation on merge, never by this skill.

Operator setup: `Docs/Automation/next-issue.md`.

## Inputs

- `next-issue` — select per §2. Never ask for an issue choice.
- `next-issue HID-N` or a Linear issue URL — that issue.
- `next-issue HID-N recover` — explicit same-operator recovery (§3).

## Rules

- Linear access: `bb mcp-gateway call linear__<tool> --args '<json>' --json`, or the loaded `mcp__bb__linear__*` tools. Windows PowerShell: escape inner quotes, `--args '{\"id\":\"HID-7\"}'`. `--args -` is not supported. Same tool names either way.
- Never pass a URL to `get_issue`; it returns 400. Parse it first (§2).
- One coordinator at a time (§1 step 7).
- Linear writes: the §4 claim only. No Linear comments. Never set Done, Canceled or Duplicate.
- GitHub: stage writers commit locally only. Only the coordinator publishes after all gates (§7). Never push to `main`, merge, close, or delete branches. Child threads never publish.
- Stage prompts may include the issue requirements a stage needs. PR titles, bodies and commit messages are written from the diff. Do not copy the Linear description or comments into them. The repo is public.
- No custom poller, no stored tokens. Use the operator's existing `gh`, Linear and BB auth.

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

## 4. Claim, environment, and stages

Claim (fresh Todo or ledger-backed Todo re-claim only):
1. Repeat the coordinator singleton check (§1), then `get_issue` again. Require same UUID, `teamId == TEAM`, branch `B`, `Todo`, `assigneeId` null or `OPERATOR`; else stop. This also applies to a ledger-backed Todo re-claim.
2. `save_issue` with `{"id":"HID-N","state":"<IN_PROGRESS id>","assignee":"<OPERATOR id>"}`. `state` takes the status ID. `assignee` takes a user ID (not `assigneeId`).
3. Immediately `get_issue` again, with no sleep. Require unchanged UUID/team/branch, `status` `In Progress` and `assigneeId == OPERATOR`. Otherwise stop: another party changed it.
4. Write the ledger claim record before spawning anything.

Stage roster. Each stage resolves a provider and model at spawn time:
- `bb provider list` must show the provider as available.
- The model must appear in `bb provider models <provider>`.
- If not, take the next entry in the fallback order and record the choice in the ledger.

| Stage | Preferred (writer or reviewer) | Fallback order |
|---|---|---|
| Spec writer, plan writer | `claude-code` `claude-sonnet-5-5`, `high` | `codex` `gpt-6.1-sol`, `high` |
| Spec reviewer, plan reviewer | `codex` `gpt-6.1-sol`, `high` | `claude-code` `claude-sonnet-5-5`, `high` |
| Implementer, small scope | `acp-cursor` `composer-2.5`, `medium` | `acp-opencode` `opencode-go/glm-5.3-flash`, `medium`; then `claude-code` `claude-sonnet-5-5`, `medium` |
| Implementer, large scope | `acp-cursor` `grok-4.6`, `medium` | `acp-opencode` `opencode-go/glm-5.3`, `medium`; then `claude-code` `claude-sonnet-5-5`, `medium` |
| Code reviewer | `codex` `gpt-6.1-sol`, `high` | `claude-code` `claude-sonnet-5-5`, `high` |

Rules:
- A reviewer must use a different provider from its writer. The implementer and the code reviewer must differ too. Pick the reviewer from the fallback when the preferred provider is the writer's.
- `acp-cursor` is not registered on every host. Check it with `bb provider list` before relying on it.
- Use no top-tier or Opus model unless the operator asks for one.

Provider-specific procedures. Check each provider can run its stage before spawning:
- Codex: `.agents/skills/<stage>/SKILL.md` exists for specify, plan, plan-review, implement, commit, pr.
- Claude: `.claude/commands/<stage>.md`.
- If a command/skill is unavailable (including other providers), read the provider-specific repo procedure directly: the Codex adapter above or `.claude/commands/<stage>.md`, following its referenced repo requirements. Missing procedure with no documented equivalent means stop. Do not require slash-command support or discard requirements when a plugin delegate is unavailable.
- Commit delegates may be performed with `git` after reading `.claude/commands/commit.md` and preserving its project steps and shared commit protocol. Publication belongs only to the coordinator (§7), even if a stage procedure mentions it.
- Mandatory Release validation is never skipped. If `/dotnet-build` or its skill is unavailable, use the equivalent documented in `.claude/rules/workflow.md`: `dotnet build src/GlobalStrategy.Core.sln -c Release > .tmp/dotnet-build.log 2>&1` (create `.tmp` if needed). Check exit status and log; stop on failure. Do not commit plugin DLLs. Other mandatory steps without an executable documented equivalent block the stage.

First stage (no environment yet):

```
bb thread spawn --project <PROJECT> --new-environment worktree --base-branch main --provider <p> --model <m> --reasoning-level <l> --title "next-issue HID-N spec" --parent-self --prompt-file <file under $BB_THREAD_STORAGE>
```

- Remote branch recovery: `--base-branch origin/B` instead of `main` (substitute `B`; explicit remote ref).
- The first prompt does not need an absolute worktree path. The worktree is the cwd.
- Every stage prompt names its coordinator parent ID and absolute ledger path; first-stage cwd is the provisioned worktree. After provisioning, `bb thread show <tid> --json` gives `environment.id`. It may be null while `starting`; check again. Then `bb environment show <env-id> --json` gives `path`; verify actual Git branch `B` there and record environment ID/path. Later prompts include that absolute cwd and require the same parent/ledger/environment.
- Later stages: `bb thread spawn ... --environment <env-id> --parent-self`. Never create a second worktree.
- Writer prompt: ensure branch `B` in the worktree. If `origin/B` exists, `git switch -c B --track origin/B` (or switch to local `B` if present). Otherwise `git switch -c B`. Then follow the stage procedure, validate and commit locally. No publication.
- Reviewer prompts: read-only. No edits, commits, pushes or PRs. Findings go in thread output.
- Wait with `bb thread wait <id>`. Read results with `bb thread output <id>`.
- Keep every spawned thread ID in `stages[]`. For a replacement, mark the old entry `superseded` and append a new entry. Advance the gate from the current attempt.

Replacing a writer (any stage retry or follow-up): the old writer must be idle and no longer able to write.
1. `bb provider-retry status <tid> --json`. If a retry is pending, `bb provider-retry cancel <tid> --json`.
2. `bb thread show <tid> --json` must confirm idle, no active background agents, and `thread.queuedMessageCount == 0`; `bb thread queue list <tid> --json` lists the queue on supported versions. If queue-list is unavailable, use the show count, never assume empty. Queued messages block replacement; do not delete them.
3. Only then spawn the replacement, in the same environment.

Resume: reuse the same coordinator and environment in the ledger (or the explicit recovery in §3). Confirm `git -C <envPath> rev-parse --abbrev-ref HEAD` equals `B`; otherwise stop. Pick the next stage from the ledger, not from artifacts alone. The next stage starts only if the previous gate is recorded as approved.

## 5. Ledger (durable evidence)

`$BB_THREAD_STORAGE/next-issue/HID-N/ledger.json`, written before each spawn and after each gate:
- `coordinator`: current thread ID, operator ID, project ID and absolute ledger path; `handoff` records prior coordinator ID/path and reason when explicitly recovered. One active issue per coordinator. A coordinator is settled only when all its issue ledgers here are `settled` and no owned stage can still write.
- `issue`: identifier, uuid, `teamId`, `branch` (`B`), `claimAt`, `recovered` (bool and reason).
- `environment`: `id`, `path`.
- `stages[]`: `name`, `title`, `threadId`, `parentThreadId`, `provider`, `model`, `reasoning`, `fallbackUsed`, `state` (`running`, `done`, `awaiting-approval`, `approved`, `rejected`, `superseded`), `commit` (SHA produced), `approval` (`{gate, decision, at, note, coordinatorThreadId, messageSequence}`) recorded only after the operator replies in the coordinator thread. Preserve original approval references on handoff.
- `pr`: `number` and `url` after publication.
- `state`: `active`, or `settled` when the issue ends (PR published, or stopped with a reason and no owned writer/pending gate). Release the coordinator marker on a settled exit (§1).

### Stage usage

From the coordinator checkout, run `python scripts/stats/collect_bb_usage.py --ledger "<absolute ledger path>"` after recording each stage outcome (including failed attempts), and before settling an owned run. It refreshes `usage.json` alongside the ledger, one entry per stage thread, including reviews and retries. Keep the report in BB thread storage. On recovery it can be regenerated from the restored ledger.

The collector reads BB's cumulative token reports, Grok's session usage, and OpenCode's session export on the provider host. It includes reported cost when available. Context-window size and usage are separate fields. Absent counters stay absent, with a reason. Summarize which stages reported totals and which did not at each gate and on exit. Collection failures are reported and do not block stage gates or publication.

To check an existing thread without writing a report, run `python scripts/stats/collect_bb_usage.py --thread <id>`. Repeat `--thread` to compare providers.

## 6. Gates (existing project gates)

- After spec and spec review: show the spec summary and reviewer concerns. Stop for the operator. Record the decision. The plan stage cannot start without `approval` on the spec gate.
- After plan and plan review: same. Record the decision.
- After implementation and code review: show concerns and the final diff summary. The operator says which to apply. Fixes go through the implementer thread in the same worktree. Publication (§7) needs an approved code-review gate.
- Clarification questions: number `0`–`9` (`10+` if needed), full text each.
- Delivery gate per stage: writer commits on `B`, `git diff --check` clean, and the validation the stage needs; reviewers report evidence without committing. Any `src/` change needs `dotnet-build` in Release (`.claude/rules/workflow.md`).
- Failed delivery, two levels:
  - First failed delivery: resume the same provider once, listing the exact unmet acceptance items.
  - Second failed delivery on that stage: switch to the next capable model in the stage's fallback order (§4). Keep the reviewer on a different provider from the new writer; move the reviewer if needed.
  - Do not keep retrying the same model, and do not shrink the task to fit a weaker model.
- Separate from the delivery rule above, `.claude/rules/workflow.md` caps repeated attempts to fix one issue at 3. After 3, stop and report what was tried and the errors.

## 7. Publish PR (explicit intent, coordinator only)

- Publish only when the operator's request asked for a PR. The `next-issue` run to a PR is that request. Also publish only after the code-review gate is approved.
- Child threads never run `gh pr create`.
- Require current coordinator ownership in the ledger, stage `parentThreadId` matching that coordinator (or its recorded handoff predecessor), and all approved gate evidence. Execute the PR workflow with cwd = `ledger.environment.path`, actual branch `B`; never from the coordinator's original checkout. Route the coordinator to that environment before invoking an adapter; after a directory-switch tool ends the turn, resume in that cwd. Stop on routing/identity mismatch.
- Re-check: `gh pr list --repo KonH/GlobalStrategy --head B --state all --json number,state,url,baseRefName,mergedAt`. Any existing PR means stop and report.
- Publish via the established project PR workflow (`.agents/skills/pr/SKILL.md` → `cd:pr`, or Claude's `cc:pr`). If the shared adapter is unavailable, `git` + `gh` are the concrete equivalent: inspect status/diff/tracking and **all** `main..HEAD` commits, draft the same PR protocol, then `git push -u origin B` followed by `gh pr create --repo KonH/GlobalStrategy --base main --head B --title <title> --body-file <file>`. Never force-push. Open the resulting PR with `gh pr view <number> --repo KonH/GlobalStrategy --web`. Missing `gh`/auth blocks publication; report it and the branch compare URL.
- Title: sanitized diff-based imperative summary, under 70 characters, no period. Body follows the shared protocol: `Fixes HID-N`, a blank line, `## Summary` (2–4 diff-based bullets), `## Test plan` (checklist of actual validation; manual checks pending stay unchecked). Do not copy private issue text. Pass multiline body via a file.
- Verify with `gh pr view <number> --repo KonH/GlobalStrategy --json number,state,baseRefName,headRefName,body,url`. Require base `main`, head `B`, body containing `Fixes HID-N`.
- Record `pr` in the ledger. Report the PR URL. Do not change Linear status. Linear's native GitHub automation handles open and merge.
- Never merge.

## 8. Stop conditions

- No eligible Todo issue.
- Claim race lost (§4).
- PR exists for `B`, or an active writer or unsettled coordinator exists.
- Prior ledger or approval evidence missing for existing work, or ownership/handoff unresolved.
- Queued messages or a pending provider retry block replacing a writer.
- Provider cannot run its stage.
- Second failed delivery on a stage with no capable fallback left: report the exact errors.
- 3 fix attempts on the same issue reached: report what was tried and the errors.
- A gate is pending: wait for the operator. This is not a failure.
