# Update and remove

## Update

An update brings the newest release of Lem to the app and to each install of its plugin on this
Mac. Do it from the board, or with `lem update` in a terminal. Both do the same steps.

### From the board

When the app or an install of the plugin is older than the newest release, the sidebar of the
board shows a notice, such as "Lem 0.4.33 is ready", with the button **Update**.

1. Click **Update**. An overlay shows the notes of each release that is newer than your app,
   the newest first. Then it shows the commands of the update in their order, and the installs
   that the update does not change.
2. Click **Update to 0.4.33**. Nothing installs before this click, and a closed overlay runs
   nothing.
3. The overlay shows each step with its command and its state: `waits`, `runs`, `done`,
   `failed` or `not run`.

After the step of the app, the board server gives its board to the new release when its merges
end. While the merges run, the overlay names them. After the last step, the page loads again and
shows the new release with no notice. When the board does not restart in two minutes, the overlay
gives `lem serve ensure`. Run that command in a terminal.

The board server asks GitHub for the releases of Lem one time in an hour at most, and never when a
page loads. When GitHub does not answer, the page shows no error and keeps the notice of the last
answer. The notice is only on the board of this Mac: a page of a
[joined computer](two-computers.md) shows none. To update that computer, run `lem update` there.

### With `lem update`

```bash
lem update
```

`lem update` asks GitHub for the releases, and prints the notes and the commands. Type `y` to
start. It says each step as it ends, and stops at the first step that fails. When each install is
at the newest release, it says so and runs nothing. `lem update --yes` asks no question. Without a
terminal, `lem update` stops if you do not add `--yes`.

On a Mac that [runs main](main.md), and from a clone of Lem's source, Lem asks GitHub for no
release and shows no notice, and `lem update` stops.

### The steps

The update does a step only for an install that is older than the newest release, in this order:

1. `brew upgrade pySilver/tap/lem` for the app. The tasks that run continue, and the keg of the
   older release stays until your next `brew cleanup`.
2. `claude plugin marketplace update lem`, when a step of the plugin in Claude Code follows.
3. `claude plugin update lem@lem --scope user` for your user.
4. `claude plugin update lem@lem --scope project`, or `--scope local`, in the folder of each
   repository that has such an install.
5. For Lem in Codex: `codex plugin marketplace remove lem` when Codex has the marketplace `lem`,
   then `codex plugin marketplace add pySilver/lem --ref v0.4.33` and `codex plugin add lem@lem`.
   When this Mac has no `codex` program, there is no step for Codex.

A step that fails stops the update. The overlay and `lem update` show its command, marked
`failed`, with the words of the command, and the steps after it as `not run`. A step that ends
with no error but leaves its install at a different release also fails. When the app stays at
the older release in this way, run `brew update`, then the update again. While an install is
behind, the notice stays. Click
**Update** again, or run `lem update` again: the update does only the steps of the installs that
are still behind.

When Lem's marketplace in Claude Code still names the older release, the update stops before a
plugin changes: the new release is not complete yet. Do the update again later.

One update runs at a time. A second **Update to 0.4.33**, or a second `lem update`, starts nothing,
and the overlay shows the steps of the update that runs.

### What the update does not change

The update changes only installs of Lem from Lem's own GitHub repository, `pySilver/lem`. The
overlay and `lem update` list each other install, and its reason:

- An install from a different repository, such as your fork, with the command that updates it by
  hand.
- An install in a repository whose folder is gone.
- An install whose release Lem cannot read, with the command that updates it by hand.

When Lem cannot read the list of plugins of Claude Code or of Codex, `lem update` stops before a
step, and the overlay shows the reason and the commands to type by hand.

When your app is not from Homebrew, the update runs no step. The overlay and `lem update` show
the notes and the commands to type by hand, and the overlay has no confirm. Install the new
release the same way as the app. [Install](install.md) gives only the Homebrew install. When you
also install the app with Homebrew, the older app stays first on your `PATH` until you remove it.

### By hand

These are the commands of the update, the app first:

```bash
brew upgrade pySilver/tap/lem
claude plugin marketplace update lem
claude plugin update lem@lem --scope project
```

When your app is 0.4.32 or older, keep this order: that app stops the commands of each session
whose plugin has a different release.

When your Claude Code settings have the `Read` rule of an older `lem doctor`, such as
`Read(//opt/homebrew/Cellar/lem/**)`, Claude Code asks again for each first read of a file of
Lem. Put the rule that `lem doctor` gives now, such as `Read(//opt/homebrew/*/lem/**)`, in its
place.

A new session loads the new plugin and replaces the board server. Update the plugin in each
repository: one board server serves them all. `lem doctor` shows each one you missed.

With [Lem's plugin for Codex](install.md#set-up-codex), `lem doctor` also gives the
line that installs the plugin of the new release in Codex.

### The board server after an update

From the release after 0.4.2, the board server also replaces itself a few seconds after an
update removes or changes its files. This occurs when:

- `brew upgrade` removes or replaces the keg of the server's release, or points
  `opt/lem` to a new keg.
- `brew upgrade python@3.14` removes the Python that the server runs on.
- An upgrade of a uv tool writes a new release into the server's folder.

The server starts `lem serve ensure` of the installed Lem. If it finds no installed Lem, it
writes the cause in `serve.log` and continues to serve what it can. The server also gives its
board to the install that the switch of [Run main](main.md) names. In each case, the server first
waits until its merges end.

### About releases

- **The app and the plugin can have different releases.** No command and no hook of Lem stops for
  this, and Lem opens a Codex task session also when Lem's plugin for Codex has a different
  version. When the plugin is newer than the app, only a command that the app does not have
  stops. Lem then adds one line, such as "Lem's app 0.4.33 is behind Lem's plugin 0.4.34; the
  owner runs `brew upgrade pySilver/tap/lem`". Run that command.
- **Auto-update** of the plugin is off by default. To turn it on, type `/plugin`, open
  **Marketplaces**, select `lem`, and turn on auto-update. Then update the app too.
- **A live session continues** with the new app, and takes the new plugin later
  ([A live task at an update](#a-live-task-at-an-update)).
- **Your release**: `lem version` gives it. `claude plugin list` shows the plugin's, on the
  `Version` line of `lem@lem`. For Codex, `codex plugin list --json` shows it, and the row
  `Lem for Codex` of `lem doctor` names it. The `runs` key of `lem version` says `release`, or `main` after
  [`lem use main`](main.md).
- **A release older than a teammate's**: git does not share `.lem/state/`, so your tasks stay
  yours. When the teammate's release adds a key to `.lem/settings.toml`, your Lem stops at each
  command and names the key. Update, and Lem goes on.

## A live task at an update

A task session that runs during an update continues in its phase. Its `lem` commands and its
hooks run the new app at once, and you do not restart the session. On a Mac that runs main, a merge
also stops no session ([A live task at a merge](main.md#a-live-task-at-a-merge)).

Lem 0.4.32 and older opened some task sessions with a part in the folder of their release, and
`brew upgrade` removes that folder:

- A Claude Code task session that loads Lem's plugin from the folder of the app. A session whose
  project loads an install of `lem@lem` keeps its plugin, because the update of the app does not
  remove that install.
- A Codex task session. It keeps its plugin, but its hooks run the program `lem-hook` from the
  folder of the app.

After the update, no hook of such a session can start the app of Lem. In a Claude Code session,
no hook of Lem runs. In a Codex session, the reach guard only refuses a command in your name from
a subagent, and it lets all other calls continue with a warning. The next `lem` command of the
session for the task stops with the code `plugin-gone`. Only the commands that show Lem or the
task, remove Lem, change which Lem this Mac runs, or give the task to a new session continue.
The session gives its task to a new session of the same phase, whose hooks run, and closes. The
work of the task stays, and you do nothing. When a session
[waits for the plan limit](board.md#the-plan-limit), the new session opens after that wait.

An interactive Claude Code session, such as a task session in agterm, loads the new plugin by
itself. When a newer release of the plugin is installed, no turn runs and the prompt box is empty,
Lem's plugin runs `/reload-plugins lem` one time for that release. Claude Code shows the command
and its result. The agents and the background commands of the session continue, and their results
come to the session after the reload. The skill texts in the system prompt of a task session stay
of the release that opened it. A session that loaded Lem 0.4.32 or older does not reload by itself.

When the reload does not take, Lem does not try that release again in the session. Lem shows one
line: "Lem 0.4.34 is installed, and the reload of this session did not take: run /reload-plugins
to load it." The line comes 30 seconds or less after the reload. When the plugin that the reload
loaded has no hooks module of Lem that loads, the line comes at your first message one minute or
more after the reload. When Claude Code asks for `--force`, the line names
`/reload-plugins --force`. Type the command that the line names to load the new plugin. Until
then, the task continues with the old plugin and the new app.

A Codex session does not reload, and continues with the plugin that it started with. In Claude
Code and in Codex, the next phase of the task opens a new session with the texts of the new
release.

After an update, agterm can start a task session again, for example when you start agterm again.
That session continues the task with the texts of the release that opened it. When the task has a
newer session, the old session only closes.

When the plugin is newer than the app, the session continues with each step that does not need a
command that the app does not have. When the task cannot continue without that command, its
session waits for you: "Waits for you" shows the task, and its row names
`brew upgrade pySilver/tap/lem`. Run that command.

A task that [waits for a release of Lem](when-lem-needs-you.md#three-points), for this cause or
another, continues when the newer release runs. The board server sends its session the message
`lem: <task> lifted`, or opens a session when none runs. The session does again the step that Lem
refused.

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
