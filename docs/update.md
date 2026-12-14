# Update and remove

Update the app first, then the plugin in each repository.
To try a change before its release, [run main](#run-main).

## Update

```bash
brew upgrade pySilver/tap/lem
claude plugin marketplace update lem
claude plugin update lem@lem --scope project
```

Run `lem doctor` to find repositories you missed.
For [Codex](codex.md#plugin), run the install command it gives for the new release.

- `lem version` shows the app’s version, commit and which copy runs.
- `claude plugin list` shows **Version** under `lem@lem`.
- `codex plugin list --json` and **Lem for Codex** in `lem doctor` show the Codex plugin’s version.

Automatic plugin updates are off by default. In Claude Code, type `/plugin` to enable them.
Open **Marketplaces**, select `lem` and turn on auto-update. Update the app yourself.

## A live task at an update

Leave the session open. Commands and hooks use the new app at once.
An idle Claude Code session with an empty prompt shows `/reload-plugins lem` and its result.
Agents and background commands continue. Codex keeps the plugin it started with.

The session keeps its original instructions, even if agterm starts it again.
The next phase gets a new session with the new instructions.
Different app and plugin versions alone do not stop a task. A task that
[waits for a release](when-lem-needs-you.md#other-waits) resumes when it arrives.

## Run main

Put `git` and `uv` on your `PATH`. Run `lem use main` for the latest merged changes on this Mac.
Lem builds its own copy and leaves your checkouts alone. Run `lem use` to check your choice.

Each new Claude Code task session uses the plugin from that build.
Codex uses its installed plugin. The board switches after its merges end.

A merge into Lem’s `main` on this Mac updates the build. Live tasks continue as at an update.
For a merge on another computer, run `lem use main` again or wait for the next local merge.

Run `lem use release` to return to Homebrew.
**When the release next saves a task, it removes fields that only `main` knows.**

## Remove

1. Merge or drop open tasks unless you want to keep them open.
2. Close the Claude Code and Codex sessions of repositories that use Lem.
   A live session can start the board again.
3. Run `lem uninstall` in a terminal. For open tasks, run `lem uninstall --force` instead.
   With `--force`, open tasks keep their branches, worktrees and repository state even with `all`.
   Read the list before you answer.

    - `yes` keeps each repository’s `.lem/state/` and `.lem/worktrees/`.
      Without a terminal, use `lem uninstall --yes` for this choice without a question.
    - `all` removes both, including the task records.
    - Both choices keep task branches and the team’s files in Git.
      **Both delete your settings and scan reports in `~/.config/lem/`.**
      Lem removes that folder and `$TMPDIR/lem-ask/`.

4. Check what stayed. Lem closes the board and its Tailscale port.
   It removes its Claude Code rules and the plugin and marketplace from `pySilver/lem`.
   Installs from a fork stay. While any `lem@lem` stays, the marketplace stays.
   The list gives the commands to remove them.
5. Commit each `.claude/settings.json` Lem names.
6. Delete the listed cronn jobs from `crontab.yml`.
7. Run `brew uninstall pySilver/tap/lem`.

## If a step stops

- **Repeated read requests**. Replace the old Claude Code `Read` rule with the one from `lem doctor`.
- **New plugin command or team key**. Run `brew upgrade pySilver/tap/lem` if the app lacks it.
- **Reload failed**. Type `/reload-plugins` or `/reload-plugins --force` as the message says.
  Until then, the old plugin stays in use.
- **`plugin-gone`**. The task moves to a new session in the same phase.
  Your work stays. A [plan limit](board.md#the-plan-limit) delays the move.
- **Build of main failed**. The merge stands. Fix the Git or uv error on the board.
  Run `lem use main` again. For `no-main-build`, run `lem use main` or `lem use release`.
  `lem use release` works even with a broken build.
- **Removal failed**. Lem keeps its home folder. Apply the fix it gives and run `lem uninstall` again.

### A task of an older release

If Lem cannot read a task record, its session repairs it. The pull request lists the repair.
With no session, run `lem session open <task> --why record`.

If **Waits for you** names the task, check what the session lost.
Restore the file from a copy, supply the missing information or tell the session to go on.
Approve any criteria it made again. Without your yes, the pull request stays **not green**.

To stop, type `/lem drop <task>`. Before [`state.keep_days`](settings.md#state) days pass,
`/lem resume <task>` starts a new request from the branch, commits and notes. Approve its criteria again.
