# Update and remove

## Update

An update brings the newest release of Lem. Update the app and the plugin together:

```bash
brew upgrade pySilver/tap/lem
claude plugin marketplace update lem
claude plugin update lem@lem --scope project
```

Then start a new session, which loads the new plugin and replaces the board server. The board
shows no note about the update. Update the plugin in each repository: one board server serves
them all. `lem doctor` shows each one you missed.

With [Lem's plugin for Codex](install.md#set-up-codex), `lem doctor` also gives the
line that installs the plugin of the new release in Codex.

From the release after 0.4.2, the board server also replaces itself a few seconds after an
update removes or changes its files. This occurs when:

- `brew upgrade` removes or replaces the keg of the server's release.
- `brew upgrade python@3.14` removes the Python that the server runs on.
- An upgrade of a uv tool writes a new release into the server's folder.

The server starts `lem serve ensure` of the installed Lem. If it finds no installed Lem, it
writes the cause in `serve.log` and continues to serve what it can. The server also gives its
board to the install that the switch of [Run main](main.md) names. In each case, the server first
waits until its merges end.

- **The app and the plugin must have the same release.** When they differ, a command of Lem stops with
  one line that names the part that is behind. `lem doctor`, `lem help`, `lem version`,
  `lem uninstall` and `lem use` still answer. The commands of the hand-over of a live task also answer (see
  [A live task at an update](#a-live-task-at-an-update)). On a Mac that
  [runs main](main.md), no command stops for this. On each Mac, Lem opens no Codex task session
  while Lem's plugin for Codex has a different version than the app.
- **Auto-update** of the plugin is off by default. To turn it on, type `/plugin`, open
  **Marketplaces**, select `lem`, and turn on auto-update. Then update the app too.
- **A live session keeps its old plugin loaded.** If the app has a different release, Lem refuses
  task commands in that session. A task session then hands its task over to a new session. In
  another session, start a new session with the matching plugin.
- **Your release**: `lem version` gives it. `claude plugin list` shows the plugin's, on the
  `Version` line of `lem@lem`. For Codex, `codex plugin list --json` shows it, and the row
  `Lem for Codex` of `lem doctor` names it. The `runs` key of `lem version` says `release`, or `main` after
  [`lem use main`](main.md).
- **A release older than a teammate's**: git does not share `.lem/state/`, so your tasks stay
  yours. When the teammate's release adds a key to `.lem/settings.toml`, your Lem stops at each
  command and names the key. Update, and Lem goes on.

## A live task at an update

A task session that runs during an update keeps the plugin of the old release. Its next `lem`
command stops. The message tells the agent of that session what to do, so you do not restart
the session. On a Mac that runs main, a merge stops no session
([A live task at a merge](main.md#a-live-task-at-a-merge)). The agent does these steps:

1. It waits until its agents and its test runs stop.
2. It commits the work that is complete.
3. It writes `handoff.md` in the task directory.
4. If it made a [probe](settings.md#other-files-of-lem), it runs `lem probe remove <task>`. If
   the command stops, the agent stops what keeps the probe and runs the command again. If the
   probe still stays, the agent tells you in one line what keeps it, and stops.
5. It runs `lem session next <task> --update`.
6. It starts the close of its own session in the background, and stops.

Lem then opens a new session for the same phase of the task. The new session loads the new
plugin. It reads the task record and `handoff.md`, and it continues from the step that the
handoff names. The old session closes when you are not in it. If it gets more work after that,
it only tells you where the task continues. When the shape ran `here`, the old session is your own
session: it does not close, it keeps its name, and it does your other work.

A question of the release before that you did not answer is asked again. The new session writes
it again in its one place ([How a task asks you](when-lem-needs-you.md#how-a-task-asks-you)). In a
talk, a line or the criteria wait at the Mac, and move to your Inbox
[when you leave the Mac](when-lem-needs-you.md#when-you-leave-the-mac). Else, and for a page of
questions of a talk, it is your Inbox.
You can answer the interview or the criteria in the Inbox before the update. Then the new session
reads your answer first and does not ask again. Then the board server takes the old question out of the Inbox.

After an update, agterm can start a task session again, for example when you start agterm again.
When that session has the instructions of the release before, it does the same steps, and Lem
opens a new session for the task. When the task has a newer session, the old session only closes.

`lem session next --update` stops while a step of the landing holds the task, for example a check
run. It also stops while a probe of the task stays. Then the agent runs `lem probe remove <task>`
itself, and runs step 5 again. It also stops when the new session would load a plugin of a
different release than the app. Then update the part that is behind, as the message tells you.
It also stops while a session on your Mac [waits for the plan limit](board.md#the-plan-limit). The
old session then stays. When its task builds or lands, the server sends it `lem: <task> status`
after 45 minutes with no work, and the session tries the steps again.

A task that [waits for a release of Lem](when-lem-needs-you.md#three-points) continues when the
newer release runs. The board server sends its session the message `lem: <task> lifted`, or opens
a session when none runs. The session does again the step that Lem refused.

## A task of an older release

An open task continues after an update, also when it began two or more releases back. You do
nothing.

A new release can fail to read a value that an older release wrote in the record of a task. Then
the command stops, changes nothing, and names what it cannot read. The session of the task
repairs the record with `lem task repair` and continues. The pull request lists the repair as a
decision of Lem. If the task has no session, the board names the command that opens one:

```bash
lem session open <task> --why record
```

The task waits for you only when the session cannot repair the record without a guess about your
choices, for example when a part of the record is gone. Then the task is blocked, "Waits for you"
shows it, and the session of the task tells you what is lost. Go to that session, and do one of
these:

- Give your yes to the criteria again, when the session made them again from the plan. The pull
  request is not green for criteria without your yes.
- Tell the session to go on, or help it with what is lost.
- Type `/lem drop <task>`.

When the record does not show its release and its revision, the session tells you. Put the file
back from a copy, or help the session.

A task that an older release stopped and that you dropped stays dropped. `/lem resume <task>`
starts a new request from the branch, its commits and the task notes. The new session asks for
your yes to the criteria.

## Remove

`lem uninstall` removes what Lem put on this computer. First close each Claude Code or Codex
session of a repository that uses Lem: a session that runs Lem after the uninstall starts the board server
again. Then run it in a terminal:

```bash
lem uninstall
```

1. Lem reads the repositories of the board, their tasks, the Claude Code settings and the cronn
   jobs. It shows a list of what it will remove and what stays.
2. Type `yes` or `all`.
    - `yes` keeps `.lem/state/` and `.lem/worktrees/` of each repository.
    - `all` also removes them. Lem removes each worktree with `git worktree remove`.
3. Lem does the steps in this order, and it shows each step:
    1. It stops the board server and closes the tailnet door.
    2. It removes the plugin `lem@lem` and the marketplace `lem` from each Claude Code scope
       where their source is Lem's own GitHub repository, `pySilver/lem`. In a scope where the
       source is a different repository, such as your fork, the plugin and the marketplace stay.
       The list names each one that stays, its source, and the `claude` commands that remove it.
       While a plugin `lem@lem` stays, Lem removes no marketplace `lem`.
    3. It removes `Bash(lem *)` and the `Read` rule of `lem doctor` from the Claude Code settings.
    4. It removes the home folder of Lem, `~/.config/lem/`, and `$TMPDIR/lem-ask/`. Your
       `settings.toml` and `machine.toml` in the home folder go with it, and the list names each
       one. If one of them is a link, Lem removes only the link. The file that the link points to
       stays, and the list names it. If that file is in a folder that Lem removes, it goes with
       that folder.
4. Do the steps that Lem gives at the end:
    - Commit each `.claude/settings.json` that Lem names.
    - Delete the cronn jobs that Lem names from the `crontab.yml` of cronn.
    - Run `brew uninstall pySilver/tap/lem`.

An open task stops `lem uninstall`. Merge or drop each open task first. With `--force`, Lem
continues and keeps the worktree, the [probes](settings.md#other-files-of-lem), the branch and
the `.lem/state/` of each open task.

`lem uninstall --yes` asks no question and keeps `.lem/state/` and `.lem/worktrees/`. Without a
terminal, `lem uninstall` stops if you do not add `--yes`.

The task branches stay. The other files of `.lem/` also stay: the settings, the profile and the
cast are the team's files in git.

When a step fails, Lem does the other steps and gives the fix. Lem then keeps its home folder. Do
the fix, and run `lem uninstall` again.
