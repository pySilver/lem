# Update and remove

Update the app and plugins on this Mac from the board or run [`lem update`](#with-lem-update).
Both update only older installs from `pySilver/lem`, app first.

## Update

### From the board

1. At a sidebar notice such as **Lem 0.4.33 is ready**, click **Update**.
2. Read the notes for releases newer than your app, newest first.
   If only plugins need an update, check their list.
   Review the commands and skipped installs. Close the window to cancel.
3. Click **Update to 0.4.33**. Nothing installs before you confirm.
4. Watch each command go from `waits` to `runs` to `done`.
   The board lists any merges that must finish before it restarts.
   After the update, the page reloads without the notice.
   If the panel gives advice for Codex, the page reloads after you close the panel.
   If you closed the panel before that advice, the panel opens again to show it.

If GitHub does not answer, the board keeps its last notice.
For a [joined computer](board.md#two-computers), run `lem update` there.

### With `lem update`

Run `lem update` to check GitHub now. Read the notes, commands and skipped installs.
If all installs are current, Lem says so and stops.
Type `y` to start the update. Lem reports each result.
Use `lem update --yes` to skip the question. Without a terminal, you need this form.

### By hand

Use this order. Skip current installs.

1. **App**. Run `brew upgrade pySilver/tap/lem`.
2. **Claude Code**. Run `claude plugin marketplace update lem`.
   For a user install, run `claude plugin update lem@lem --scope user`.
   In each repository, use the command for its scope.

    - `claude plugin update lem@lem --scope project`
    - `claude plugin update lem@lem --scope local`

3. **[Codex](codex.md#plugin)**. If Codex lists the `lem` marketplace, run `codex plugin marketplace remove lem`.
   Replace `VERSION` with the release number in `codex plugin marketplace add pySilver/lem --ref vVERSION`.
   Run that command, then `codex plugin add lem@lem`.

Run `lem doctor` for missed installs and the Codex command.

- `lem version` shows the app’s version, commit and which copy runs.
- `claude plugin list` shows **Version** under `lem@lem`.
- `codex plugin list --json -m lem` and **Lem for Codex** in `lem doctor` show the Codex plugin’s version.

Automatic plugin updates are off by default. In Claude Code, type `/plugin`.
Open **Marketplaces**, select `lem` and turn on auto-update. Update the app yourself.

## A live task at an update

Leave the session open. Commands and hooks use the new app at once.
Your tasks continue. The older Homebrew release stays on disk until your next `brew cleanup`.
An idle Claude Code session with an empty prompt shows `/reload-plugins lem` and its result.
Agents and background commands continue.
An update of Lem in Codex removes the plugin folder of an open Codex conversation. [Resume it](#sessions-and-removal).

The session keeps its original instructions, even if agterm starts it again.
The next phase gets a new session with the new instructions.
Different app and plugin versions alone do not stop a task. A task that
[waits for a release](when-lem-needs-you.md#other-waits) resumes when it arrives.

## Run main

Put `git` and `uv` on your `PATH`. Run `lem use main` for the latest merged changes on this Mac.
Lem builds a copy outside your checkouts. Run `lem use` to check your choice.

Each new Claude Code task session uses the plugin from that build.
Codex uses its installed plugin. The board switches after its merges end.

Each merge into Lem’s `main` on this Mac updates the build. Your tasks continue.
For a merge on another computer, run `lem use main` again or wait for the next local merge.

On `main`, Lem skips release checks. The board shows no release notice and `lem update` stops.
Run `lem use release` to return to Homebrew before you update.
**An older release can lose task details that only `main` uses.**

If Lem reports `record-form` or `newer-release`, your task stays intact.
Update Lem and try again. If the latest release cannot save your task, run `lem use main`.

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

4. Check the list. Lem closes the board and its Tailscale port.
   It removes its Claude Code rules and the plugin and marketplace from `pySilver/lem`.
   Lem keeps installs from forks and the marketplace for any remaining `lem@lem` install.
   The list gives the removal commands.
5. Commit each `.claude/settings.json` Lem names.
6. Delete the listed cronn jobs from `crontab.yml`.
7. Run `brew uninstall pySilver/tap/lem`.

## If a step stops

### The update

- **Update in progress**. A second attempt starts nothing. Watch the steps on the board.
- **No reply after you confirm**. The update can still run. Check the sidebar notice before you try again.
- **`failed`**. Read the command and its output. Later steps say `not run`.
  The wrong version also counts as a failure.
  If you still have the older app, run `brew update`.
  If the Claude Code marketplace still lists the old release, try again later.
  The notice stays until all installs are current. Retry with **Update** or `lem update`.
- **No restart**. Wait for the listed merges. If the board shows `lem serve ensure` after two minutes, run it in a terminal.
- **Skipped install**. For a fork or an unreadable version, use the command Lem gives.
  Lem skips missing folders. It skips Codex if it cannot find `codex`.
- **No confirmation button**. If Lem cannot read a plugin list, the update stops. Use the commands on the board.
  For an app outside Homebrew, the board and `lem update` show the steps to take by hand.
  Update the app with its original install method.
  A second install with Homebrew leaves the first app ahead of it on your `PATH`.
- **Source clone**. As on [main](#run-main), Lem skips release checks and `lem update` stops.
  Use the installed app’s `lem update`.

### Sessions and removal

- **Repeated read requests**. Replace the old Claude Code `Read` rule with the one from `lem doctor`.
- **New plugin command or team key**. Run `brew upgrade pySilver/tap/lem` if the app lacks it.
- **Reload failed**. Type `/reload-plugins` or `/reload-plugins --force` as the message says.
  Until then, the old plugin stays in use.
- **"Hook failed" in Codex**. Each turn shows "Hook failed" and "No such file or directory (os error 2)".
  The conversation was open on this Mac when the update installed Lem in Codex again.
  Codex removed the old plugin folder, which the conversation still uses. `lem update` and the board give these steps.
  If that install failed, first apply the remedy of the failed step.
  Quit the conversation. In its folder, run `codex resume`. Select the conversation in the list.
  For the newest conversation, run `codex resume --last`.
  `codex resume` opens the recorded conversation again, so you lose no conversation.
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
Approve any criteria the session recreated. Otherwise, the pull request stays **not green**.

To stop, type `/lem drop <task>`. Before [`state.keep_days`](settings.md#state) days pass,
`/lem resume <task>` starts a new request from the branch, commits and notes. Approve its criteria again.
