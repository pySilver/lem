# Run main

`main` is the newest merged change of Lem, before a release. You can run it on your Mac in place
of the Homebrew release. `lem use main` runs Lem's own build of `main`, `lem use release` goes
back to the Homebrew release, and `lem use` shows which of the two runs:

```bash
lem use main
lem use release
lem use
```

## Lem's own build of main

`lem use main` needs `git` and `uv` on your `PATH`. It clones Lem's repository from GitHub into
`~/.config/lem/main/`, and makes a build of the newest commit of `main` there with
`uv sync --locked`. It never reads or changes a checkout of yours. Then it writes `main` into the
switch, the file `~/.config/lem/runs`.

While the switch says `main`, on this Mac:

- The Homebrew `lem` sends each command and each hook of the plugin to the build of `main`.
  Only `lem use` and `lem uninstall` stay in the release.
- The board server gives its board to the build of `main` when its merges end.
- Each new Claude Code task session loads the plugin of the build. A Codex task session loads
  the plugin that Codex has installed.
- No command stops because the plugin of a session and the app have different releases.
- Lem asks GitHub for no release, and the board shows no notice of a new release.
  [`lem update`](update.md#with-lem-update) stops: run `lem use release` first.

## A merge moves the build

When a task of Lem's own repository merges into `main` on this Mac, `lem land merged` moves the
build to the new commit. The board server then gives its board to the new build. A merge from
another computer, or a new release, comes to this Mac at the next such merge, or when you run
`lem use main` again.

A merge makes no release, no tag and no new version. Lem's maintainer makes the releases, at night and by hand.
Each other computer keeps its Homebrew release until it updates.

When a move fails, the task still lands, and the build stays at its commit. Each board then shows
the problem with the words of git or uv. Correct the cause, and run `lem use main` to move the
build again.

## What `lem version` shows

- `runs`: `release` for the Homebrew release, and `main` for the build of `main`.
- `version`: the version of the release, or the version that `main` names.
- `commit`: the commit of the release, or the commit of the build.
- `moved`: the end of the last move of the build, or `null` when no move ran. After a move that
  ended well, it has `"done": true` and the commit. After a move that failed, it has
  `"done": false` and the words of git or uv.

## A live task at a merge

A task session that runs at a merge continues. Its `lem` commands and its hooks run the new build
at once. The skill texts that it read at its start stay of the older commit.

When such a text names a command or an option that the merge removed, the command fails. Lem then
adds a line that names the step to do, or the older commit of the session and `lem help` for the
commands of now. The session does that step, and the task continues in the same session. The next
phase of the task opens a new session: a new Claude Code session loads the new build, and a new
Codex session loads the plugin that Codex has installed.

## Go back to the release

```bash
lem use release
```

Use it when the build of `main` fails. `lem use` always runs in the Homebrew release, so it also
works when each other command of `main` fails. After it, each new task session runs the release,
and the board server too when its merges end.

When the switch says `main` and there is no complete build, each `lem` command but `lem use` and
`lem uninstall` stops with `no-main-build`. Run `lem use release`, or `lem use main` to make the build again.

On the release, an open task whose record the release cannot read waits for its session to repair
it ([A task of an older release](update.md#a-task-of-an-older-release)). When the release next
writes the record of a task, it removes each key that `main` added to that record.
