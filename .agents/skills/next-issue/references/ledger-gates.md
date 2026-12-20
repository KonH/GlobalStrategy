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
