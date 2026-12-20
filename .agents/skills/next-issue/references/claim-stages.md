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
| Implementer, small scope | `acp-grok` `composer-2.5`, `medium` | `acp-opencode` `opencode-go/glm-5.3-flash`, `medium`; then `claude-code` `claude-sonnet-5-5`, `medium` |
| Implementer, large scope | `acp-grok` `grok-4.6`, `medium` | `acp-opencode` `opencode-go/glm-5.3`, `medium`; then `claude-code` `claude-sonnet-5-5`, `medium` |
| Code reviewer | `codex` `gpt-6.1-sol`, `high` | `claude-code` `claude-sonnet-5-5`, `high` |

Rules:
- A reviewer must use a different provider from its writer. The implementer and the code reviewer must differ too. Pick the reviewer from the fallback when the preferred provider is the writer's.
- Check the preferred provider with `bb provider list` before relying on it.
- Use no top-tier or Opus model unless the operator asks for one.

Provider-specific procedures. Check each provider can run its stage before spawning:
- Codex: `.agents/skills/<stage>/SKILL.md` exists for specify, plan, plan-review, implement, commit, pr.
- Claude: `.claude/skills/<stage>/SKILL.md`.
- If a command/skill is unavailable (including other providers), read the provider-specific repo procedure directly: the Codex adapter above or `.claude/skills/<stage>/SKILL.md`, following its referenced repo requirements. Missing procedure with no documented equivalent means stop. Do not require slash-command support or discard requirements when a plugin delegate is unavailable.
- Commit delegates may be performed with `git` after reading `.claude/skills/commit/SKILL.md` and preserving its project steps and shared commit protocol. Publication belongs only to the coordinator (§7), even if a stage procedure mentions it.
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
