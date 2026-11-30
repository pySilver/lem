# A conflict in a built file is repaired by its build command

careful: yes, because Lem runs a command the settings name in the middle of a rebase and commits what it writes: "Lem reads a project's settings wrong: what must never go wrong, the checks or who lands taken from a file the branch changed", and "A pull request says green when it should not", if a rebuilt file reached the pull request with no checks after it.

## Acceptance criteria

Size: full, because the change adds a table to the settings, a step inside the landing's rebase, and a line of the pull request, each with its own rule.

1. When the rebase of a task's landing stops on a conflict whose files are all files the settings name as built, Lem runs each file's command, takes what it writes, and the rebase goes on, with no builder.
   1. The base's settings name `skills/lem/assets/vendor/board-app.js` as built by `npm --prefix tools/board-kit run build`.
   2. Task `board-card` changed `tools/board-kit/controllers/card.js` and `board-app.js`, and landed on `main`.
   3. Task `board-form` changed `tools/board-kit/controllers/form.js` and `board-app.js`, and comes to `lem land base board-form`.
   4. The rebase stops: `board-app.js` conflicts, and no other file does.
   5. Lem runs the command in the task's worktree, takes the new `board-app.js`, and the rebase goes on to its end.
   6. `lem land base board-form` ends with exit 0, names `board-app.js` as rebuilt, and `lem land next board-form` names `checks`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_base_rebuild.py::test_a_stop_in_a_built_file_alone_is_rebuilt_noted_on_the_mark_and_recorded` in `tests/unit/landing/test_base_rebuild.py`, `tests/fakes/git.py`
   - test: `.venv/bin/python -I -B tests --level journeys tests/journeys/landing/test_base.py::test_a_conflict_in_a_built_file_alone_is_rebuilt_at_each_landing_with_no_builder` in `tests/journeys/landing/test_base.py`, `tests/journeys/test_skeleton.py`, `tests/journeys/landing/test_review.py`
2. When the rebase stops on a built file and on another file at once, the conflict goes to a builder as today, and the refusal names every file.
   1. Task `board-form` changed `tools/board-kit/controllers/card.js` and `board-app.js`, and so did task `board-card`, which landed.
   2. The rebase stops on `card.js` and `board-app.js`.
   3. Lem runs no command; the rebase is undone, and `lem land base` refuses `conflict` with both files, as today.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_base_rebuild.py::test_a_stop_in_a_built_file_and_a_source_goes_to_a_builder_and_runs_no_command` in `tests/unit/landing/test_base_rebuild.py`, `tests/fakes/git.py`
3. When a build command fails, or changes a file the settings do not name as built, the conflict goes to a builder as today, and the command's output is kept.
   1. The rebase stops on `board-app.js` alone.
   2. Lem runs its command, and the command ends with exit 1, or it writes `tools/board-kit/package-lock.json` too.
   3. The rebase is undone, and `lem land base` refuses `conflict` with `board-app.js`; its why says the command failed, or names the other file it changed, and gives the path of the file that holds the command's output.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_base_rebuild.py::test_a_rebuild_that_fails_goes_to_a_builder_with_why_and_the_file_of_its_output tests/unit/landing/test_base_rebuild.py::test_a_command_past_its_time_limit_fails_the_rebuild` in `tests/unit/landing/test_base_rebuild.py`, `tests/fakes/git.py`
4. The built files and their commands come from the settings of the base, never from the task's branch: a branch that adds `board-app.js` to the built files gets no rebuild from that line, and its conflict goes to a builder.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_world_rules.py::test_a_built_line_of_the_tasks_branch_reaches_no_rule tests/unit/settings/test_load.py::test_a_tasks_branch_that_adds_a_built_file_adds_none_to_the_team` in `tests/unit/landing/test_world_rules.py`, `tests/unit/settings/test_load.py`
5. The pull request of a task whose built file Lem rebuilt says so, with the command that ran: "board-app.js: a conflict with the base, rebuilt by `npm --prefix tools/board-kit run build`; its diff is the build's output". The checks that make the pull request green ran after the rebuild, so its green covers the rebuilt file.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_pr_rebuilt.py::test_a_plain_landing_names_each_file_lem_rebuilt_with_the_command_that_ran` in `tests/unit/landing/test_pr_rebuilt.py`, `tests/unit/landing/test_propose.py`, `tests/unit/landing/proposals.py`, `tests/unit/landing/worlds.py`
6. A pull request that GitHub calls conflicting because of a built file alone is repaired the same way, with no word from the owner: its session runs the landing again, Lem rebuilds the file at the rebase, the checks run again, no builder starts, and the pull request's text gets the line of criterion 5.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_pr_rebuilt.py::test_a_conflicting_pull_request_rebuilt_by_lem_says_so_and_names_no_builder` in `tests/unit/landing/test_pr_rebuilt.py`, `tests/unit/landing/test_propose.py`, `tests/unit/landing/proposals.py`, `tests/unit/landing/worlds.py`
7. The settings page describes the table of built files, with `skills/lem/assets/vendor/board-app.js` and the command that builds it as its example; this repository names it in its own settings in a small task after the release that ships the table.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/test_docs.py::test_the_section_of_built_says_when_lem_runs_a_command tests/unit/settings/test_docs.py::test_the_section_of_built_gives_the_board_app_and_its_command` in `tests/unit/settings/test_docs.py`

## How it works

```mermaid
flowchart TD
  A["The rebase stops on a conflict"] --> B{"Are all the files built files of the base's settings?"}
  B -->|"no"| X["Undo the rebase, refuse conflict: a builder resolves it"]
  B -->|"yes"| C["Run each file's command in the worktree"]
  C --> D{"Exit 0, and only built files changed?"}
  D -->|"no"| X
  D -->|"yes"| E["Take the built files, go on with the rebase"]
  E --> F{"Does the rebase stop again?"}
  F -->|"yes"| B
  F -->|"no"| G["The rebase ends: the checks come next"]
```

## Tasks

1. **The table of built files.** A new table `[built]` in the team's settings, one line for each
   built file: its path, relative to the root of the checkout, and the command that writes it, run
   by `/bin/sh -c` at the root of the task's worktree. It is valid in `.lem/settings.toml` only
   (`TEAM_ONLY`, as `[checks]`), so it is read from the main checkout as the base has it
   (`settings/load.py`, `team_of`), and it reaches the landing through `Rules`
   (`app/landing/world.py`, `rules`). `docs/settings.md` gets its section and the row of the table
   of places; `tests/unit/settings/` holds the struct, the place and the count of keys. Serves
   criteria 4 and 7 (the page). Files: `src/lem/settings/team.py`, `src/lem/settings/places.py`,
   `src/lem/settings/effective.py`, `src/lem/model/landing/world.py`, `src/lem/app/landing/world.py`,
   `docs/settings.md`, `tests/unit/settings/`. The section says that the table is optional and
   empty when no file names it, that `lem init` writes no line of it, that Lem runs each command
   with no question, only in a task's worktree at the rebase of its landing, never on a rebase or
   a merge of the developer's own, that one command may stand on several lines, and what a failed
   command leads to (the personas' read, developer 7, newcomer 7, teammate 7).
2. **The rebuild inside the rebase.** In `app/landing/base.py`, when the rebase returns a conflict
   whose files are all built files of the rules, Lem runs the command of each file once (a command
   that two files share runs once), with its output appended to a file in the task's folder
   (`rebuild.log`, as `app/tasks/setup.py` keeps `setup.log`), checks what the command wrote,
   stages the built files, and goes on with the rebase with no editor; it does so again at each
   stop. The check (plan talk, question 4): before the command, Lem deletes each built file of the
   stop from the worktree, so a command that writes no file leaves it missing, never git's conflict
   markers; and Lem reads, before and after the command, the paths that differ in the worktree
   from the index, the paths that differ in the index from `HEAD`, and the untracked paths git
   does not ignore. A built file of the stop that is missing after it, or a path that changed and
   that the settings do not name as built with a command that ran at this stop (a formatter's
   rewrite of a source the replay staged, a source the command staged, a lock file, a new
   `build-report.txt`), fails the rebuild; a second path that the settings name with a command
   that ran (`bundle.js.map` beside `bundle.js`) is taken and staged with it, as criterion 1's
   "takes what it writes" says (the ladder, decision 4). Lem's
   rebase, and each go-on after a rebuild, run with git's recorded resolutions off
   (`-c rerere.enabled=false`; plan talk, question 5), so the files of a stop are exactly the files
   git leaves unmerged: a resolution git recalls and stages by itself (`rerere.autoupdate`) can no
   longer hide a source file of a mixed conflict, and the rebase's stop reads unmerged files only
   (the staged-file fallback of `adapters/git_cli_stops.py`, `conflicted`, leaves the rebase). A
   go-on that stops with no unmerged file (a hook, a commit git refuses) is the refusal of today
   (`GitRefused`), never a conflict, so the rebuild never runs again on the file it staged. A stop with
   another file, a command with an exit other than 0, a command stopped at its time limit
   (decision "A time limit of five minutes on each command"), a failed check, or a stop that git cannot go
   on from, ends in the stop of today
   (`app/landing/base_stop.py`): the rebase is undone and `conflict` is refused with every file of
   the stops, and its why names the failed command or the other file, and the log's path. The pure
   choice (all files built or not, which commands run) and the texts are in `model/landing/`; the
   git acts it needs (stage the named paths, go on with a stopped rebase, the paths that differ
   from the index and the untracked paths git does not ignore) are new methods of the git port with their adapter, their fake and their contract
   case. Lem records the rebuild as the conflict's `Resolution`, as a builder's resolution leaves
   it (decision "A rebuild is the resolution of its conflict"). The record of each rebuild, the
   path with the command that ran as this run read it from the rules, lives in two new keys with
   an empty default, which the release before reads (plan talk, question 6; the ladder, decision
   5): Lem writes it on the rebase's mark (`Based`, written by `base_kept.marked` before the
   rebase) at each rebuild, before the rebase goes on. When the rebase is recorded
   (`base.recorded`, `base_kept.kept`), also on the way of recovery after a process that stopped
   once the rebase ended (`base.stayed`, which reads the mark through `base_after.recovered`), the
   entries move to a list on the landing (`Landing`), which adds them up over the landing's
   rebases and conflicts, the latest command for each path. A rebase that Lem undoes drops them
   with the mark (`base_stop.back`, `base_kept.unmarked`), and so does a new mark that replaces a
   stale one after a manual abort (`base_said.in_progress`), so no line names a rebuild that an
   abort discarded. The pull request's line reads the landing's list, never the settings at the
   proposal, and a later conflict of the landing does not drop it. After the undo of a
   failed rebuild, the worktree is as before the rebase, its tracked files and its untracked ones:
   Lem removes the untracked paths the command made (in the after set and not in the before set)
   before the undo, so the next landing finds no file that makes it refuse an unready worktree
   (`model/landing/start_said.py`, `unready`). A test holds each of the three inputs above and the
   worktree after the undo (the personas' read, teammate 3; plan talk, question 4). Serves criteria 1, 2,
   3, 4 and 6. Files: `src/lem/app/landing/base.py`, `src/lem/app/landing/base_stop.py`, a new
   module beside them for the rebuild, `src/lem/model/landing/` (a new module, and
   `base_stops.py` for the texts), `src/lem/ports/git.py`, `src/lem/adapters/git_cli_acts.py`,
   `src/lem/records/landing/start.py`, `src/lem/records/landing/record.py`, `tests/fakes/git.py`, `tests/unit/landing/test_base.py`,
   `tests/contract/suites/git.py`, `tests/journeys/landing/test_base.py`.
3. **What the owner and the sessions read.** The pull request names each file Lem rebuilt with
   its line of criterion 5, on a plain landing and on a conflicting one (`app/landing/pr_sync.py`
   and the notes `propose` writes). `skills/lem/stages/land.md`, step 2, and
   `skills/lem/stages/conflict.md` say that a conflict in built files alone is rebuilt by the step
   and needs no builder, and that the refusal still comes for the rest. A builder that repairs a
   conflict of a built file and a source file together resolves the source and writes the built
   file with its command, never by hand: the refusal's fix names that command, and
   `skills/lem/prompts/landing.md` says so (the personas' read, developer 2). The guide that tells the
   landing (`docs/merge.md` or `docs/pull-request.md`, where a conflict is told) says the same in
   STE. This repository's `.lem/settings.toml` is not changed: the installed Lem 0.4.3 refuses a
   table it does not know (breaker 6, the owner's B, decision 7). In its place, a backlog item
   `docs/backlog/this-repository-names-board-app-js-as-built.md`, `worth: later`, holds the small
   task that adds the `[built]` line of `board-app.js`, with the command of the decision below and
   its comment, once a release that reads `[built]` is installed. The pull request's text says
   that the line comes after the release. Serves criteria 5 and 7.
   Files: `src/lem/app/landing/pr_sync.py` and the module of the notes, their unit tests,
   `skills/lem/stages/land.md`, `skills/lem/stages/conflict.md`, `skills/lem/prompts/landing.md`,
   `docs/` (the guide), the backlog item, `tests/unit/texts/test_landing_texts.py`.

## Decisions

- **`[built]` is a table of path to command** [decided, the lead]. One line for each file, as
  `[peers]` maps a host to its door, so a command that writes two files is named on both lines and
  runs once. A list of tables (`[[built]]`) is dropped by `effective.merged`, which merges only
  tables (`src/lem/settings/effective.py`), and a key under `[checks]` would put a command Lem runs
  at the rebase among the commands of the checks.
- **Team file only** [decided, the lead]. A command Lem runs at the rebase is the team's, as the
  checks are, and the main checkout's read keeps a branch from adding one (criterion 4).
- **A command that changes a file that is not built stops the rebuild** [decided, the lead]. Lem
  stages only the built files whose command ran; a change elsewhere (a lock file, a source in the
  worktree or staged in the index, a new untracked file git does not ignore) is a sign that the command is not what the settings say, so the conflict goes
  to a builder with the file named. Correct by construction or loud: no file is left changed and
  not staged in the middle of a rebase. A built file is deleted before its command runs, so the
  command's exit alone never stands for its output (plan talk, question 4).
- **A time limit of five minutes on each command** [decided, the lead; changed in the plan talk,
  question 7]. The guard of a stopped session does not see a hung build: it reads a session only
  while no shell runs (`src/lem/app/sessions/guard_rule.py`, `Facts.working`), and `lem land base`
  runs in the session's shell in the foreground (`skills/lem/stages/land.md`, step 2), unlike the
  checks, which run in the background. A command that does not end holds the task's step lock
  (`app/landing/step.py`, `landed`) with the rebase in progress, until the agent's own limit on a
  shell call cuts it (ten minutes in Claude Code, `harness/claude-code.md`, "run-in-background")
  and leaves the rebase for the next run to recover. So Lem stops a command at five minutes, with
  its process group, writes so into `rebuild.log`, and the conflict goes to a builder as for a
  command that failed (criterion 3). Five minutes is a guess, below that ten-minute limit; the
  board's build is not timed (unmeasured). The input is real here: `npm ci` with no network or a
  registry that stalls retries for minutes. The ladder kept it (decision 3, the gate: cheap), against
  one limit for all the rebuilds of a run.
- **A rebuild is the resolution of its conflict** [decided, the lead; changed in the plan talk,
  question 3]. Lem writes the `Resolution` a builder's resolution leaves
  (`src/lem/records/landing/start.py`, `Resolution`; `src/lem/model/landing/base_kept.py`,
  `conflicted` and `resolved`): the files it rebuilt, the tip before, the tip after and the base.
  So each step after it is the step of today for a resolved conflict: the rebuilt file is in
  `unshown`, the one read of the resolution reads it (`lem land read`, `stages/conflict.md`), and a
  clean read carries the owner's approval and the merge read
  (`src/lem/model/landing/resolution.py`, `tip_carries`; `proposal_carry.judged`), as the ruling
  says: "the approval stands through a moved base and a conflict" (2026-11-25). A careful request
  carries nothing over it, as over any resolved conflict. A rebuild that left no resolution would
  end a standing approval at the next proposal (`standing.standing`), with no defect found.
- **This repository's own line comes after the release** [the owner, breaker 6, decision 7;
  criterion 7 changed, record 8]. Lem 0.4.3 refuses a settings table it does not know (tag
  `v0.4.3`, `src/lem/settings/files.py`, `placed`), and the main checkout follows `main` after a
  merge, so the line on `main` would stop every `lem` command here until a release. This task
  ships the reader, the page and the example; a small task adds the line after the release.
- **The command of this repository** [decided, the lead; it lands with the later small task]. `npm --prefix tools/board-kit ci &&
  npm --prefix tools/board-kit run build -- --keep-icons`: a task's worktree has no
  `tools/board-kit/node_modules` (its setup runs `npm ci` at the root only), and the icons need the
  Font Awesome Pro download in the owner's home (`tools/board-kit/build.mjs`, `SVGS`), so the
  build keeps `board-icons.json` and only `board-app.js` is named. The build also copies `pele.js`
  from `node_modules`, the same bytes the lock file gives, so it changes no tracked file. Run once
  in this task's fresh worktree on `8554b199`, 2026-11-30: exit 0, and `git status --short` showed
  no tracked file changed, so the build gives `board-app.js` byte for byte as `main` holds it.
- **The merge of a feature's sync stays as it is** [decided, the lead]. `lem task sync` takes the
  base by a merge commit and leaves a conflict for a builder (`src/lem/app/tasks/sync_tip.py`); the
  ask names the rebase of `lem land base` and a conflicting pull request, and both take the rebase.

## What it will not verify

- A real conflict of two board tasks in this repository: the table takes effect here only after
  the release and the small task that adds its line (criteria 4 and 7). The journey makes the same
  conflict in a throwaway repository with a build command of its own.
- `npm --prefix tools/board-kit ci` with no network: npm takes its packages from the machine's
  cache, as the setup's `npm ci` does.

## Plan talk

Who argued the plan:

- the reviewer: Codex, GPT 6.2 Sol at high effort, as its pane's status line showed it (the seat
  `codex/gpt-6.2-sol:high`, from `.lem/settings.toml`); it sat alone, with no stand-in;
- the defender: Claude Code, Opus 5.5 at high effort, as its pane's status line showed it.
- Not the same family. Seven turns; the bound of the rules is 30.

The list, numbered as the reviewer gave it, and how each question ended:

1. **The installed release refuses the new table.** Lem 0.4.3 refuses a table it does not know
   (`settings/files.py`, `placed`, refusal `settings-key`), and `app/landing/merged.py`
   fast-forwards the main checkout after a merge, so once Task 3's `[built]` line is on `main`,
   every `lem` command in this repository refuses until a release that reads it is installed.
   **Open**: no repair keeps criterion 7 as approved, so step 5 takes it with three sequences:
   (a) the line lands with this task, and the repository refuses until a release; (b) the line
   comes after the release that ships the reader, which changes the rule of criterion 7; (c) a
   release ships the reader first, then this task adds the table (the reviewer's). Step 5: the
   gate held it; the personas split (the teammate leaned to B, the developer to C, no vote for A);
   the dialectic confirmed that B and C change the rule of criterion 7; both experts (Fable and
   Astra) picked B, the line in a small task after the release. That pick changes the rule of an
   approved criterion, so the breaker took it to the owner (breaker 6, cause `criteria`), and Task
   3 keeps the line until he answers.
2. **Which base supplies the command, and what it authorizes.** Settled, refuted: `team_of`
   reads `settings/base.py`, `team_text`, the one reader of every guarding setting, by design
   (audit M-F5), and `[checks] setup` and `commands` already run the branch's own code in the
   worktree (`app/tasks/setup.py`, `ran`). Settled by the two, not checked by the review.
3. **A rebuild ended a standing approval.** Settled, repaired at the cause (2d24e9b5): the
   decision "No carry of a review over a rebuild" became "A rebuild is the resolution of its
   conflict". Its hold (a clean carry, then an approval, then a rebuild) was refuted: a builder's
   resolution meets the same `review_due.resolution_due` and `resolution.tip_carries` today, and
   Task 3 owns the line of `pr_sync.summary`. Settled by the two, not checked by the review.
4. **What proves the build wrote only what it may.** Repaired (58dd6a10), then a **design
   choice**: the repair's check refuses a second file the settings name with the same command when
   the stop does not hold it (`bundle.js.map`), against criterion 1's "takes what it writes", and a
   worktree-to-index read misses a source the command stages. Kept: the check as at 16d9d35e.
   Other side: the allowed set is every path the settings name with a command that ran, and the
   index is compared before and after too. Step 5 took the other side (decision 4, the gate:
   checkable against criteria 1 and 3), and Task 2 says it.
5. **A mixed conflict that git half resolved.** Settled, repaired (40aabf45): Lem's rebase runs
   with `rerere.enabled=false` and reads unmerged files only. Settled by the two, not checked by
   the review.
6. **The command the pull request names.** Repaired at the cause (702eb526), then a **design
   choice**: a later conflict's resolution replaces the one that held `rebuilt`, and a cut before
   the go-on leaves a waiting resolution whose `rebuilt` a manual abort (`base_said.in_progress`)
   never clears. Kept: `rebuilt` on the `Resolution`. Other side: the entries on the landing,
   added up over its rebases, written on the mark and dropped with an undone one. Step 5 took the
   other side (decision 5, the gate: checkable in `base_kept.conflicted`), and Task 2 says it.
7. **A build that does not return.** Repaired at the cause (16d9d35e), then a **design choice**:
   the limit is for each command, while the agent's limit (ten minutes) is for the whole
   foreground call, so several slow builds in one rebase can pass it and leave a rebase that
   `base_said.blocked` refuses; a retry meets the same sum. Kept: five minutes for each command.
   Other side: a limit on the rebuilds of one run, under the agent's limit. The board build is not
   timed (unmeasured). Step 5 kept five minutes for each command (decision 3, the gate: cheap).

Each mechanism a repair added, with the decision it sits on and the reviewer's word:

- the check of what a command wrote (question 4): a layer over "A command that changes a file
  that is not built stops the rebuild", which rests on criterion 3; it closed as a design choice;
- git's recorded resolutions off in Lem's rebase (question 5): a layer over the plan's choice to
  read a stop's files from the adapter, which rests on criterion 2; closed, the layer stays;
- the five-minute limit (question 7): at the cause, "No time limit" changed.

Raised after the first turn and not argued: none. Additions refused as unpriced: none.

What changed in the plan, by question and by task:

- Task 2: the rebuild is recorded as the conflict's `Resolution` (3); the command's output is
  checked, a built file deleted before its command, untracked files compared and removed on a
  failure (4); the rebase runs with recorded resolutions off and reads unmerged files only (5);
  `rebuilt` moved from `Based` to the `Resolution`, written at the rebuild (6); a command stopped
  at its time limit fails the rebuild (7).
- Decisions: "A rebuild is the resolution of its conflict" (3), "A command that changes a file
  that is not built stops the rebuild" with untracked files and the deletion (4), "A time limit of
  five minutes on each command" (7).
