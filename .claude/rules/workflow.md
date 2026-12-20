# Workflow & Tool Usage

## Use dedicated tools — never the shell for what they already handle

| Need | Use |
|---|---|
| Read a file | `Read` |
| Write / create a file | `Write` |
| Edit a file | `Edit` (Read first if the file already exists) |
| Search file contents | `Grep` |
| Find files by name/pattern | `Glob` |
| Unity asset / scene changes | `unity-plugins` skill first, then `unity-pipeline` (`unity command --project-path`); after script edits `unity recompile` must succeed, then console errors |
| Delete a Unity asset | drive the open Editor via `unity command`, or delete the asset files if no Editor is reachable |

The shell is for things with no dedicated tool: `git`, `dotnet build`, image generation scripts, `unity` CLI.

Prefer file tools over the shell for listing and editing. A shell call may require a permission prompt depending on the host; dedicated tools usually do not.

### After changes under `src/` — always Release-build

Whenever you edit, add, or delete anything under `src/`, finish the turn by running `/dotnet-build Release` (or the equivalent `dotnet-build` skill / `dotnet build src/GlobalStrategy.Core.sln -c Release` logged to `.tmp/dotnet-build.log`). Do this even if you already ran Debug tests earlier — Release updates `Assets/Plugins/Core/` DLLs that Unity consumes. Stop and report if the build fails. Do **not** commit those DLLs (gitignored).

Before the first Unity Editor / CLI action in a session, run the `unity-plugins` skill (`python scripts/unity/ensure_plugin_dlls.py`). Open with `unity open <absolute-checkout>` (positional). Pass `--project-path` / `UNITY_PROJECT_PATH` only on commands whose `--help` lists them (`status`, `command`, `recompile`, `pipeline install`/`upgrade`) — another GlobalStrategy Editor is not this project.

Unity dirties `Assets/UI/Fonts/*.asset` during Editor use. Always `git restore --worktree --staged -- "Assets/UI/Fonts/*.asset"` unless the user explicitly asked to keep a font-asset change (see `.claude/rules/unity/fonts.md`).

## Work autonomously — do not ask for approval on intermediate steps

Act, then report the outcome. Do not narrate what you are about to do and then ask whether to proceed.

Normal work that needs no confirmation: reading files, searching, writing/editing files, Unity CLI status/recompile, checking the console, spawning sub-agents.

Still confirm before: deleting files or branches, force-pushing, creating PRs, sending messages to external services, any action that is hard to reverse or affects shared state.

**Explicit approval checkpoints (do not skip these):**
- After `/specify` writes a spec — present it to the user and stop; do not run `/plan` until the user approves
- After `/plan` surfaces constitution violations — present each violation and wait for user to confirm resolution before finalising the plan
- After `/plan` writes a plan — stop and wait for user feedback before proceeding
- After `/plan-review` — present concerns and wait for user to say which to apply
- After `/code-review` — present concerns and wait for user to say which to apply

"No approval" means: do not prompt during implementation for reading/writing/editing files, using tools, Unity CLI status/recompile, or running searches. Those are internal work steps, not decisions that need user input.

## When stuck — cap retries at 3

After 3 failed attempts fixing the same issue, stop instead of trying a 4th variation on the same approach:
- State what was tried and the specific error each attempt produced
- Check 2-3 similar implementations already in the codebase for a different pattern
- Reconsider whether the abstraction level is wrong or the problem should be split, rather than repeating the same fix with small tweaks

## Edit indentation tip

When `Edit` fails due to tab/space mismatch, `Read` the exact line range to copy the raw indentation from the output, then retry.
