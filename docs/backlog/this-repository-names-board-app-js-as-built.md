---
worth: later
where: .lem/settings.toml
added: 2026-11-30
---
# This repository names board-app.js as built

Lem reads a table `[built]` in a project's `.lem/settings.toml`: when the rebase of a landing
stops on a conflict in built files alone, Lem runs each file's command and goes on with no
builder (task `built-file-conflict-runs-its-build`, `docs/plans/2026-11-30-built-file-conflict-runs-its-build.md`).
This repository has such a file: two board tasks that change `tools/board-kit/controllers/card.js`
and `tools/board-kit/controllers/form.js` both change `skills/lem/assets/vendor/board-app.js`, and
the second to land meets a conflict there that a builder resolves by hand today.

Once a release of Lem that reads `[built]` is installed on the owner's Mac, a small task adds to
this repository's `.lem/settings.toml`:

```toml
# The board's script. A task's worktree has no tools/board-kit/node_modules (its setup runs
# `npm ci` at the root only), so the command installs them first. The icons need the Font
# Awesome Pro download in the owner's home (tools/board-kit/build.mjs, SVGS), so the build keeps
# board-icons.json, and only board-app.js is named here. The build also copies pele.js from
# node_modules, the bytes the lock file gives, so it changes no other tracked file.
[built]
"skills/lem/assets/vendor/board-app.js" = "npm --prefix tools/board-kit ci && npm --prefix tools/board-kit run build -- --keep-icons"
```

The command is the plan's decision "The command of this repository": run in the task's fresh
worktree on `8554b199`, 2026-11-30, it ended with exit 0, and `git status --short` showed no
tracked file changed.

Why it waits: Lem 0.4.3 refuses a table it does not know (tag `v0.4.3`,
`src/lem/settings/files.py`, `placed`, refusal `settings-key`: "[built] is no table of Lem's"),
and the main checkout follows `main` after a merge. With the line on `main` before the release,
every `lem` command in this repository would refuse until the release is installed. The owner
chose this order on breaker 6 of that task (his B, decision 7 of the plan).
