# Lem's own settings let the merge agent merge a careful change, and name board-app.js as built

> **Status: built** in `b4fd71d3d`. Its line `careful = "agent"` went with the key `branch.careful`
> in step 6c of the repair round of 2026-12-01 (`feat(landing): a careful topic no longer makes
> the merge the owner's, and branch.careful goes`); the line that names `board-app.js` as built
> stays.

careful: yes, because the plan edits `.lem/settings.toml` so that the merge agent, not the owner, merges a careful change here: "Lem reads a project's settings wrong: what must never go wrong, the checks or who lands taken from a file the branch changed", and "The landing lets through a change that should not land: ... one a person should merge".

## Acceptance criteria

Size: full, because the change edits `.lem/settings.toml`, which says who merges a change here, and Lem takes every edit of that file as careful.

1. In Lem's own repository, the merge agent merges a careful change that it finds right, and the owner reads it afterwards in "Read what merged".
   1. A careful task of Lem's own repository passes its checks and its full review.
   2. The merge agent reads it and finds it right.
   3. The merge agent merges its pull request and does not call the owner.
   4. The task waits in "Read what merged" until the owner's "Seen".
   - no test: a line of this repository's settings; the merge rule it turns on is held by the tests of merge-agent-merges-careful-change, and `lem settings show` gives `branch.careful` with its file
2. When the rebase of a landing in Lem's own repository stops on a conflict in `skills/lem/assets/vendor/board-app.js` alone, Lem builds the file again and the landing goes on with no builder.
   1. A board task that changed `tools/board-kit/controllers/form.js` landed on `main`.
   2. A second board task changed `tools/board-kit/controllers/card.js`, and its rebase stops on a conflict in `board-app.js` alone.
   3. Lem runs `npm --prefix tools/board-kit ci && npm --prefix tools/board-kit run build -- --keep-icons` in the task's worktree.
   4. The rebase goes on, and the pull request says that `board-app.js` was rebuilt by that command.
   - no test: a line of this repository's settings; the rebuild it turns on is held by the tests of built-file-conflict-runs-its-build, and `lem settings show` gives `built` with the line
3. A teammate who reads only the log of `main` sees that a careful change in Lem's own repository is now merged by the merge agent: the commit's message says so in plain words, and not only that a line of the settings was added.
   - no test: a commit message, which the review reads

## Tasks

1. **The two lines, and the two items gone.** In `.lem/settings.toml`: `careful = "agent"` under
   `[branch]`, after `land`, with a comment over it in the words of the one `lem init` writes
   (`src/lem/app/init/template.py`), and the comment over `land` loses its two sentences about a
   later commit and the backlog item; a `[built]` table after `[checks]` with the one line
   `"skills/lem/assets/vendor/board-app.js" = "npm --prefix tools/board-kit ci && npm --prefix tools/board-kit run build -- --keep-icons"`
   and the comment the item gives over it. `git rm` of
   `docs/backlog/this-repository-names-board-app-js-as-built.md` and
   `docs/backlog/lem-s-own-settings-turn-on-careful-agent-after-the-release-that-reads-it.md`.
   One commit, whose message says in plain words that a careful change of Lem's own repository is
   from now on merged by the merge agent when it finds it right, and read by the owner afterwards
   in "Read what merged"; which careful changes still wait for a person (a look only the owner can
   give, a criterion that must change, a change he did not ask for, and a task he called careful
   himself); and that `board-app.js` is now rebuilt by its command at a rebase that stops on it
   alone (the personas' read, criterion 3). After the commit, the read of the branch's file by the
   installed app in a throwaway clone (decision "The branch's file is read once by the installed
   app after the commit"). Serves 1, 2 and 3.

   The branch's commit message does not reach `main`: with `branch.history = "squash"` the one
   commit on `main` takes the report's commit subject (the pull request's title), and Lem writes
   its body from the task's decisions and the line `Lem task: SLUG` (`stages/land.md`, step 8;
   `src/lem/model/landing/merge_lines.py`, `squash_body`). So the subject carries criterion 3 by
   itself, and the lead writes it into the report as
   `chore(settings): a careful change here is now merged by the merge agent when it finds it right`.
   The branch commit's message above stays, for the pull request and its review.

## Decisions

- **The command of board-app.js** [decided, Lem, decision 1]. The long form of the backlog item,
  not the short form of the ask: a task's worktree has no `tools/board-kit/node_modules`, and the
  icons need the owner's Font Awesome Pro download. The lead of
  built-file-conflict-runs-its-build ran it in a fresh worktree on `8554b199`, 2026-11-30: exit 0,
  no tracked file changed. `docs/settings.md` gives the same command as its example.
- **Both backlog items leave with this task** [decided, Lem, decision 3]. The task's record holds
  only the board-app.js item; the other one names this change as its whole fix and says that the
  commit that adds the line removes it.
- **No test for the criteria** [decided, the lead]. Each is a line of this repository's settings or
  the commit subject on `main`, not a rule of Lem's code: the rule that the merge agent merges a careful change
  under `careful = "agent"` is held by the tests of merge-agent-merges-careful-change, and the
  rebuild of a built file by those of built-file-conflict-runs-its-build. A test that reads this
  repository's own settings file would hold a value, not a behavior.
- **The branch's file is read once by the installed app after the commit** [decided, the
  defender, question 1 of the plan talk]. Nothing on the landing's path reads the branch's copy of
  `.lem/settings.toml`: `lem settings show` in the worktree reads the main checkout
  (`src/lem/store/places.py`, `checkout_of`), so does the test entry's choice of levels
  (`tests/levels.py`, `base_of`), and no test of the checks loads this repository's own file. A
  value that Lem 0.4.4 refuses (`careful = "agnet"`, a key of `[built]` that is no path) would
  pass every check, and after the merge the main checkout takes it: then every `lem` command of
  this repository refuses on the owner's Mac, and the fix cannot land through Lem. So after its
  commit, and before its report, the builder clones the task's branch into the task directory as
  `CLONE`, makes an empty folder `HOME_DIR` beside it, runs
  `XDG_CONFIG_HOME=HOME_DIR LEM_SERVE=off lem --repo CLONE settings show`, sees `branch.careful` =
  `"agent"` and `built` with the one key and its command, and removes both folders; a refusal is
  fixed in the same commit, and the read runs again. Every `lem` command adds the repository it
  runs in to the list of workspaces in Lem's home (`src/lem/cli/listing.py`, `listed_then`), also
  with `LEM_SERVE=off`, so the read without `XDG_CONFIG_HOME` leaves the clone in the owner's
  `~/.config/lem/workspaces.json` and `push.json`; with it, that entry goes into `HOME_DIR`
  (`src/lem/kernel/paths.py`, `home`). The defender's probe on 2026-11-30 showed both: the shasum
  of the owner's two files did not change with `XDG_CONFIG_HOME` set (decision 5, the gate). The
  app reads the file as the clone's local `main` has it, so the clone's `main` is set to the
  branch's tip first (`git checkout -B main BRANCH`), the state of `main` after the merge: a clone
  with no local `main` refuses with `settings-base`, and one whose `main` is `origin/main` reads
  the old file (the builder, 2026-11-30, decision 6). The defender ran it on 2026-11-30 on the
  branch's tip, and a `careful = "agnet"` gave the refusal `settings` at `$.branch.careful`.
  `LEM_SERVE=off` keeps the command from the owner's board server. This is a step of the builder,
  no code of Lem: it sits on existing code, the landing's read of the settings from the main
  checkout (`docs/settings.md`, "A task branch cannot change ... who merges"), which no task
  changes.
- **The Mac mini** [the ask]. It runs Lem 0.4.2, which refuses the file after the merge until it
  updates; the ask names this, and this task does not touch that machine.

## What it will not verify

- A careful merge by the merge agent in this repository, and a real rebuild of `board-app.js` at a
  rebase: each comes with the first task that meets it after the merge. This task's own landing
  still reads `branch.careful` from the main checkout as `main` has it before the merge, so the
  owner merges this one.
- The paths of criterion 2's case, `tools/board-kit/controllers/form.js` and
  `tools/board-kit/controllers/card.js`, are the backlog item's names: they are on no branch
  (`git log --all` names no commit of either), and the controllers that the bundle takes are the
  ones `tools/board-kit/controllers/index.js` imports in `CONTROLLERS`. The two board tasks of
  2026-11-30 changed `controllers/newtask.js` (`11072776`) and `controllers/stream.js`
  (`c09869a5`), and each changed `board-app.js`: that pair is the real case. The case holds for
  any two sources that the bundle takes. The criterion stays as the owner approved it, and the
  plan reads its two paths as an example of such sources, not as files that exist.

## Plan talk

Who argued the plan:

- The reviewer: Codex, GPT 6.2 Sol at high (its pane's status line), on the seat
  `codex/gpt-6.2-sol:high` of `.lem/settings.toml`. The defender is Claude Code, so the two are
  not the same family.
- The defender: Claude Code, Opus 5.5 at high (its pane's status line).

The questions of the reviewer's first turn, and how each ended:

1. **How does the check in "No test for the criteria" verify the proposed settings before the
   merge?** `lem settings show` in the worktree and the test entry's choice of levels read the main
   checkout, so a wrong value on the branch passes every check. A design choice. The plan's
   position, as the talk left it: after its commit the builder reads the branch's file with the
   installed app in a throwaway clone (decision "The branch's file is read once by the installed
   app after the commit", commit `d3fce326`), which sits on existing code: the landing reads the
   settings from the main checkout (`src/lem/app/landing/world.py`). The reviewer's position: that
   read adds the clone to the owner's `~/.config/lem/workspaces.json` before it reads the settings,
   and removing the clone leaves the entry (`src/lem/cli/listing.py`, `listed_then`;
   `src/lem/board/workspaces.py`, `changed`). The defender confirmed it on the owner's Mac and had
   no refutation. The reversed position is no read: the decision "No test for the criteria" alone.
   `stages/plan.md`, step 5, took it after the talk: the gate's judge found it checkable, with an
   option the two positions left out, Lem's home in a throwaway folder (`XDG_CONFIG_HOME`,
   `src/lem/kernel/paths.py`, `home`); the defender's probe showed that the owner's
   `workspaces.json` and `push.json` stay as they were with it, so the kept decision stands with
   that folder (decision 5, `--by gate`), written into the decision of question 1.
2. **Which text carries criterion 3 into the squash commit on `main`?** Settled: with
   `branch.history = "squash"` only the report's commit subject reaches `main` with Lem's body, so
   task 1 names the subject, which says that a careful change here is now merged by the merge agent
   (commit `848469e8`; `src/lem/model/landing/merge_lines.py`, `squash_body`). The reviewer then
   held that the subject leaves out the owner's later read; the refutation: criterion 3 as approved
   (digest `b47c7fcaaba4`) asks only who merges, and "Read what merged" is criterion 1, step 4.
   Settled by the two, not checked by the review.
3. **Which existing board sources make the example in criterion 2 possible?** Settled:
   `controllers/form.js` and `controllers/card.js` are on no branch; the plan now reads them as an
   example and names the real pair, `controllers/newtask.js` (`11072776`) and
   `controllers/stream.js` (`c09869a5`), each of which changed `board-app.js`; the criterion stays
   as approved (commit `bf5c7fea`). Settled by the two, not checked by the review.

Each mechanism a repair added: the read of the branch's file in a throwaway clone (question 1), a
step of the builder over existing code, the landing's read of the settings from the main checkout;
the reviewer's word: holds, layer over that read, for the leftover in the owner's home.

Raised after the first turn, not argued: none. Additions refused as unpriced: none.

What changed in the plan: task 1 gained the read of the branch's file after its commit (question
1) and the commit subject that reaches `main` (question 2); "Decisions" gained the decision of
question 1, and "No test for the criteria" names the commit subject on `main`; "What it will not
verify" gained the line on criterion 2's paths (question 3).
