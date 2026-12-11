# Plan: a fresh Lem after each merge

careful: yes, because the owner called it careful (2026-12-11T16:57:11Z), and the plan reaches three of his topics: it changes the words of the ruling "When the two versions differ, Lem stops with one line" (criterion 4), it changes which plugin each task session loads ("Lem as a plugin does not load"), and a step after each merge writes a checkout on his Mac ("Lem changes a developer's repository without his word": only Lem's own checkout in Lem's home folder, never his main checkout).

## Acceptance criteria

Size: full, because the merge step, the app's start, the board's server, the plugin of every session and the docs change together.

1. After a merge into `main`, this Mac runs that merge: the merge step moves Lem's own checkout of `main` to the merge's commit and brings its environment in line, and `lem version` in any repository of this Mac prints the merge's commit and says that this Mac runs `main`. Example: the task `board-small-visual-fixes` merges as `abc1234`, and `lem version` in mybaze prints `0.4.29`, `abc1234` and `main`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/cli/test_launch.py::test_an_installed_lem_whose_switch_says_main_runs_the_build_of_main tests/unit/cli/test_launch.py::test_the_release_a_mac_with_no_switch_a_checkout_and_the_build_run_their_own_code tests/unit/cli/test_launch.py::test_the_scripts_lem_and_lem_hook_start_the_launcher_which_replaces_its_process` in `tests/unit/cli/test_launch.py`
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_main_build.py::test_a_move_links_only_a_whole_build_and_a_failed_one_leaves_current_where_it_was` in `tests/contract/test_main_build.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/main_build/test_old_builds.py::test_old_builds_go_but_never_the_one_current_names_nor_the_three_newest` in `tests/unit/main_build/test_old_builds.py`
2. The board's server runs the merge's code after the merge, with no install and no command of the owner. Example: the board fix of `abc1234` shows at `http://127.0.0.1:4536` once the merge step ends.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/test_install_replaces.py::test_on_a_mac_with_a_switch_only_the_install_it_names_replaces_another` in `tests/unit/board/test_install_replaces.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/service/test_stop_waits.py::test_the_stop_route_refuses_while_a_merge_runs_and_after_a_stop_no_merge_starts tests/unit/board/test_install_replaces.py::test_a_server_of_an_install_the_switch_does_not_name_runs_no_merge_from_its_start` in `tests/unit/board/service/test_stop_waits.py` `tests/unit/board/test_install_replaces.py`
3. A new session of any task, in any repository of this Mac, loads the plugin of the merge. Example: a task opened in mybaze after `abc1234` reads the stage files of `abc1234`, not those of the tag `v0.4.29`.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_harness.py::test_on_a_mac_that_runs_main_each_new_session_loads_the_build_current_names_now` in `tests/contract/test_harness.py`
4. A task session that was open at the merge goes on with no stop, also at a release commit: no `lem` command refuses it with `version`, and its next session loads the plugin of the merge.
   1. The session of `export-notes-in-order` builds, with the plugin of `abc1234`.
   2. The task `board-small-visual-fixes` merges as `def5678`.
   3. The next `lem` command of that session runs.
   4. At the change of phase, the landing's session loads the plugin of `def5678`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/cli/test_version_guard_on_main.py::test_no_lem_command_refuses_with_version_while_the_app_is_a_build_of_main tests/unit/cli/test_version_guard_on_main.py::test_no_hook_falls_silent_for_a_plugin_of_another_version_on_a_build_of_main` in `tests/unit/cli/test_version_guard_on_main.py`
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_harness.py::test_on_a_mac_that_runs_main_each_new_session_loads_the_build_current_names_now` in `tests/contract/test_harness.py`
5. The main checkout reaches no session: only Lem's own checkout of `main` moves, and no session loads the main checkout's branch or its uncommitted work. Example: the main checkout stands on `fix/x` with an uncommitted edit of `skills/lem/SKILL.md`; after the merge `abc1234`, a new session reads `SKILL.md` of `abc1234`.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_main_build.py::test_a_merge_of_lem_moves_only_its_own_clone_and_the_main_checkout_reaches_no_session` in `tests/contract/test_main_build.py`
6. One `lem` command takes this Mac to the Homebrew release, and back to `main`, and it works when Lem of `main` faults at its start.
   1. The merge `abc1234` breaks `lem`: each command faults.
   2. The owner runs the command for the release.
   3. `lem version` prints `0.4.29`, `20d124433` and that this Mac runs the release; the board's server and new sessions run the release.
   4. A task repairs `main`, and the same command with `main` takes this Mac back to `main`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/cli/test_launch.py::test_lem_use_stays_in_the_release_while_the_build_of_main_faults tests/unit/cli/test_launch.py::test_lem_refuses_with_the_way_back_when_the_switch_says_main_and_no_build_runs tests/unit/cli/test_launch.py::test_lem_hook_runs_the_release_when_the_switch_says_main_and_no_build_runs tests/unit/cli/test_version_guard_on_main.py::test_lem_use_answers_whatever_the_versions` in `tests/unit/cli/test_launch.py` `tests/unit/cli/test_version_guard_on_main.py`
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_main_build.py::test_lem_use_names_main_only_after_a_whole_move_and_goes_back_whatever_main_is` in `tests/contract/test_main_build.py`
7. Another machine with Lem from Homebrew sees no change: the plugin's marketplace entry stays on the tag, and no merge makes a release, a tag or a version. Example: the Mac mini keeps `0.4.29` and the plugin of `v0.4.29` after the merge `abc1234`.
   - no test: the change keeps behavior on a Mac with no switch, and the suite holds it: `tests/unit/cli/test_launch.py::test_the_release_a_mac_with_no_switch_a_checkout_and_the_build_run_their_own_code`, the no-switch rows of `tests/unit/board/test_install_replaces.py`, the exact launch line of `tests/contract/test_harness.py::test_the_launch_line_names_the_task_the_seat_the_plugin_and_the_brief`, and `tests/release/test_version.py`, which checks that the marketplace entry clones the tag; no merge writes a version, a tag or the marketplace entry.
8. `AGENTS.md` and the docs pages say how this Mac runs `main`, the command of criterion 6, and that a release stays by hand on the owner's word. Example: `docs/update.md` names the command and what `lem version` prints for each of the two.
   - no test: the docs pages and `AGENTS.md` are a text for people, the writer's task, and reach no topic; they were looked at on the built site at the widths of `AGENTS.md`.


## How it works

Each `lem` on this Mac is Homebrew's. From the release that carries this plan, Homebrew's `lem`
and `lem-hook` first read one word in Lem's home folder, the switch. When it says `main`, they
start the `lem` of Lem's own build of `main` with the same words; `lem use` alone always runs in
the release, so the way back works when `main` is broken.

```mermaid
flowchart TD
  A["The owner or a session runs lem WORDS"] --> B{"Are the words lem use?"}
  B -->|"yes"| R["The release runs them"]
  B -->|"no"| C{"Does the switch say main?"}
  C -->|"no"| R
  C -->|"yes"| D{"Is the build of main there?"}
  D -->|"yes"| M["The build of main runs them"]
  D -->|"no"| F["lem refuses: main has no build, lem use release goes back"]
```

After a merge of a task of Lem's own repository, the merge step moves Lem's own build of `main`:

```mermaid
sequenceDiagram
  participant S as Board server
  participant H as Lem's home folder
  participant N as New task session
  S->>S: lem land merged of a task of Lem
  S->>H: fetch origin main into Lem's own clone
  S->>H: make the folder of the new commit and run uv sync in it
  S->>H: point the link current at the new folder
  S->>S: its look sees that it no longer runs current, waits for its merges, hands over
  N->>H: lem session open names current as the plugin folder
```

Lem's home folder (`~/.config/lem`, or under `XDG_CONFIG_HOME`) holds:

- `runs`: the switch, one word, `main` or `release`. No file is `release`.
- `main/clone/`: Lem's own clone of the repository, made by `lem use main` from the HTTPS URL that
  `repository` of the app's own `.claude-plugin/plugin.json` gives (`https://github.com/pySilver/lem`,
  with `.git` after it). The installed app carries that file and no `marketplace.json`
  (`pyproject.toml`, the wheel's `force-include`; question 5 of the plan talk), and a test of the
  first clone builds its made-up installed app with `plugin.json` alone. Never the owner's main
  checkout.
- `main/builds/COMMIT/`: one folder for each commit, a detached worktree of the clone with its own
  `.venv` from `uv sync --locked`, made whole before anything points at it; its file `built`, the
  last thing the move writes, says it is whole.
- `main/current`: the link to the newest whole build, switched in one rename.

## How it holds the load

About 17 merges a day and up to 14 open task sessions (the approval's load). A move takes one
fetch, one worktree and one `uv sync --locked` from uv's cache, under one lock in Lem's home
folder, so two merges close together move one after the other, each to the tip of `origin/main`
it fetched; the time of one move is not measured (task 1 measures it on this Mac and puts it in its
report). An open session is never touched by a move: its next `lem` goes through the switch to the
new build, and its hooks too. The board server is replaced once for each move, after its own
merges end. Old builds stay for 48 hours and at least the three newest stay (a guess, so that a
process that still runs from one, the board server or a long check, keeps its files; a session's
plugin names the link, not a build); older ones go at the next move.

## Tasks

1. **Lem's own build of `main`, and the command `lem use`.** Tests after: the shape of the git
   and uv calls decides where its cases go. Serves criteria 1, 5, 6 and 7.
   - A module of the switch and the places above, standard library only, since tasks 2 and 4 read
     it on every start (the same rule as `src/lem/hooks/`): read the switch, the link `current`,
     the folder of a build, and whether a package folder is a build of `main`.
   - The move: under one lock in Lem's home folder, fetch `origin/main` into the clone, make the
     build folder of its commit when it is not whole (a detached worktree, then `uv sync --locked`
     with the absolute path of `uv` that `lem use main` found and kept), switch `current` in one
     rename, then remove the old builds by the rule of "How it holds the load". A build is whole
     only when its mark, a file `built` in the build folder, is there: the move writes it last,
     after `uv sync --locked` ended with exit 0, and a build folder with no mark, which a stopped
     move left, is removed (`git worktree remove --force`) and made again (question 7 of the plan
     talk). Only a whole build is ever linked as `current`. A build that fails leaves `current`
     where it was and says why with git's or uv's words. It never reads, writes or moves the main
     checkout of any repository.
   - `lem use main`: makes the clone when it is not there, runs the move, writes `runs = main`,
     then runs `lem serve ensure` of the build. `lem use release`: writes `runs = release`, runs
     `lem serve ensure` of the release, and its `say` names the two cases of decision 7: a record
     that the release cannot read, which the task's own session repairs
     (`skills/lem/stages/record.md`), and a key that `main` added, which the release's next save of
     that record drops. `lem use` alone
     says which of the two runs. It is answered by the release's own code (task 2 keeps it there).
   - `lem version` prints one more key, `runs`: `main` for a build of `main`, `release` for an
     installed app, and null for any other checkout (a worktree's `.venv`). The commit of a build is
     its HEAD, as for a checkout today (`src/lem/cli/version.py:commit`).
   - Check that `lem uninstall` removes the folder `main/` and the switch with the rest of Lem's
     home folder; add them where it does not.
   - Files: a new module beside `src/lem/kernel/paths.py` or in `src/lem/hooks/` for the places
     (where import-linter's layers allow a standard-library module that the launcher imports), a
     new app module for the move, `src/lem/cli/` for `use` (a new noun in `src/lem/cli/nouns.py`),
     `src/lem/cli/version.py`, and `src/lem/cli/uninstall/` if needed.
2. **The release starts the build of `main`, and the guard stays silent on `main`.** Tests first:
   the launcher's rule takes facts (the words, whether the app is an installed one, the switch,
   whether the build is there) and returns one result, so a red unit case tells its builder what to
   make. Serves criteria 1, 4 and 6.
   - New entry points in `pyproject.toml` (`[project.scripts]`): `lem` and `lem-hook` start a
     standard-library launcher first. In an installed app (its package holds `data`, the rule of
     `src/lem/kernel/paths.py:root`) whose switch says `main`, it replaces its own process with
     `current/.venv/bin/lem` (or `lem-hook`) of the build and the same words. `lem use ...` never
     leaves the release. A checkout never redirects, so a worktree's `.venv/bin/lem` runs its own
     code, and a build of `main` never starts itself again. When the switch says `main` and the
     build's `lem` is not there or not executable, `lem` refuses with the JSON envelope (a new
     code, the why, and the fix `lem use release` or `lem use main`); `lem-hook` runs the release's
     own hook then, since a hook never fails a session.
   - `hooks/run` reads the switch first, by the same `XDG_CONFIG_HOME` rule, and starts the build's
     `lem-hook` when it says `main`, so that a session whose plugin is of `main` starts one Python
     for a hook, not two. Measure the time of the `load-fence` and `corrections` hooks with `time`
     on this Mac before and after, and put both numbers with their command in the report: the
     correction hook is a topic ("slows every message he types").
   - The version guard (`src/lem/__main__.py:refusal`, `src/lem/hooks/main.py:run`,
     `src/lem/app/sessions/hand_checks.py:loads_this_release`) and the doctor's version row
     (`src/lem/cli/doctor/app_rows.py`) say nothing when the app that runs is a build of `main`:
     every plugin a session of this Mac loaded is then of `main` or of the release, and criterion 4
     says no `lem` command refuses it with `version`, also at a release commit. Everywhere else
     the guard stays as it is.
   - In a build of `main`, the release's `lem` is the build's own command for the check of
     another `lem` first on the PATH (`src/lem/hooks/other.py:own_command, other_lem`, and the
     doctor's `src/lem/cli/doctor/app_rows.py:lem_row`, which uses the same compare): the first
     `lem` on the PATH is the launcher that sent the command to the build, so the session-start
     line and the doctor's row say nothing for it. They never tell the owner to put a build's
     `.venv/bin` first, which would pin that build and miss the way back; a `lem` first on the
     PATH that is neither the release's nor the build's still gets the line of today (question 9
     of the plan talk).
   - `use` joins the commands that answer whatever the versions (`src/lem/__main__.py:UNCHECKED`),
     and `lem use` starts the board of the install it names in its own process, by the function
     `lem serve ensure` calls (`src/lem/board/ensure.py:ensure`), never as a second `lem` command
     that the guard could refuse (question 3 of the plan talk).
   - A word that a later build removed. The ruling keeps no older command word
     (`docs/rulings/rulings.md`, "No word of a Lem before is kept"), so a live session whose stage
     text came from an older commit can call a command or an option that a merge removed since,
     as 54bb73703 removed `lem task park`, and Click ends it with exit 2. On a Mac that runs
     `main`, in a task's session (`LEM_TASK`) whose `LEM_PLUGIN_COMMIT` (task 5) is not the
     running build's commit, Click's usage error gets one more line on standard error: the
     session's texts are of the older commit COMMIT, and the task goes on in a fresh session of the
     same phase, with the steps of `src/lem/cli/version_guard.py:STEPS`. The exit stays 2, and a
     session of the running commit gets Click's error alone.
   - What each change of the app does to a live task session, with the plugin it loaded:
     - a merge here, the app moves from `main` A to `main` B: no `version` refusal; a removed word
       gets the line above.
     - `lem use release`, from `main` to the release: `lem use` itself answers; after it the
       release's guard holds as today, so a session whose plugin is of another version hands over
       by `version_guard.STEPS`, and one of the same version goes on.
     - `lem use main`, from the release to `main`: no `version` refusal, as for a merge.
   - Files: a new launcher module, `pyproject.toml`, `hooks/run`, `src/lem/__main__.py`,
     `src/lem/hooks/main.py`, `src/lem/app/sessions/hand_checks.py`,
     `src/lem/cli/doctor/app_rows.py`, `src/lem/cli/lazy.py`, `src/lem/hooks/other.py`.
3. **A merge of Lem moves Lem's own build.** Tests after: where the step hooks into
   `lem land merged` decides where its case goes. Serves criteria 1 and 5.
   - After `followed()` in `src/lem/app/landing/merged.py`, when the switch says `main`, the
     task's repository is Lem's own (its `origin` URL and the URL of the clone name the same
     GitHub repository, compared as host, owner and name, so that SSH and HTTPS match), and the
     merge went into `main` (`destination` of the record's `Merged`,
     `src/lem/records/landing/merge.py`), run the move of task 1. A part of a feature that lands
     into its feature's branch moves nothing (question 8 of the plan talk). A merge step that a
     refused edit of the pull request's text stops (`merge_text.edited`) has not ended: the move
     comes with its next try, as the main checkout's follow does today.
   - A move that fails does not stop the landing, as a checkout that cannot follow does not
     (`src/lem/app/landing/merged.py:followed`): the task lands. The move's end has its own place,
     never the merge's `left_behind`, which the landing reads as the base checkout that did not
     follow (`skills/lem/stages/land.md`, step 8). Each move writes its last end into Lem's home
     folder, `main/moved` (the commit it went for, and done, or why it failed in git's or uv's
     words). The board's server reads that file in its look and shows a board problem while it
     holds a failure, with `lem use main` as the way to run the move again; the next move that
     ends whole clears it. `lem version` prints it beside `runs`, as `moved`. The server's log
     says each end (question 10 of the plan talk).
   - The main checkout keeps following `origin/main` as it does today
     (`src/lem/app/landing/merge_world.py:base_checkout`); the move never reads it.
   - Files: `src/lem/app/landing/merged.py`, the move's module of task 1, `src/lem/cli/version.py`, and the board's look that shows a problem (`src/lem/board/duties/context.py:show`).
4. **The board server runs the install the switch names.** Tests first for the replace rule, a
   rule of facts; tests after for the hand-over. Serves criterion 2.
   - `src/lem/board/install.py:replaces`: on a Mac with a switch file, the switch alone decides.
     The install the switch names now (the build `current` names, or the release) replaces a
     running server of another install, and an install the switch does not name replaces none,
     whatever its release: so a `serve ensure` of `main` 0.4.30 that started before `lem use
     release` does not take the board back from the release 0.4.29 (question 2 of the plan
     talk). With no switch file, the rule of today, a higher release.
   - The stop waits for the server's merges, at the one place every stop passes: the server's
     stop route (`src/lem/board/own.py:stop`). While a merge thread of its own runs
     (`src/lem/board/duties/merge_run.py:started`, `memory.start_merge`), it refuses the stop
     with a line that says a merge runs; once it accepts a stop, it starts no merge. The two take
     one lock in the server's memory, so no merge starts between the check and the stop. A
     `serve ensure` whose stop is refused leaves that server as it is and says so in `serve.log`
     (`src/lem/board/halt.py:stopped`, `ensure.managed`); the server's own look hands over once
     its merges end. So a session's hook, `lem use` and the server's own look all wait the same
     way, and `lem serve restart` of the owner too: its refusal names the merge and says to run it
     again when the merge ends.
   - `src/lem/board/replaced.py` and `src/lem/board/handover.py`: the server's own look (every 5
     seconds) also finds that it is not the install the switch names (`current` moved, or the
     switch changed), and hands over to Homebrew's `lem serve ensure`, which the launcher sends to
     the named install. A refused stop is tried again at the next look.
     `successor` for a build of `main` is Homebrew's `lem`, not the `lem` beside the build's own
     Python, which would be the old build's.
   - The look at the start (decision 16 of the task's log, the plan talk's question 2): on a Mac
     with a switch, a server asks once at its start, before its loops run, whether it is the
     install the switch names. While it is not, `memory.start_merge`
     (`src/lem/board/duties/memory.py`) refuses every merge, under the lock it holds already, and
     the server hands over at once through the same look. So a server that a late `serve ensure`
     of another install starts (the stale path of `ensure.kept`, an empty port in
     `ensure.managed`) serves for a moment and runs no merge. The gate is in `start_merge`, not in
     the order of the loops: the hand-over's `serve ensure` runs on its own and can end after the
     duties' first turn (`src/lem/board/duties/runner.py:TICK`, 20 seconds).
   - Files: `src/lem/board/install.py`, `src/lem/board/own.py`, `src/lem/board/halt.py`,
     `src/lem/board/ensure.py`, `src/lem/board/duties/memory.py`, `src/lem/board/replaced.py`,
     `src/lem/board/handover.py`.
5. **Each new task session loads the plugin of `main`.** Tests after: the launch line's shape
   decides the case. Serves criteria 3 and 4.
   - `src/lem/adapters/harness_claude.py:plugin_folder`, and through it `lem session open`, `lem
     session plugin-dir` and the plan talk's pair: on a Mac whose switch says `main`, the folder is
     the link `current`, also when the project enables the installed `lem@lem`. Claude Code's docs
     say that a `--plugin-dir` plugin replaces a same-named installed marketplace plugin for that
     session (code.claude.com/docs/en/plugins/loading, "Name conflicts", read 2026-12-11).
   - Claude Code keeps the link: a plugin loaded with `--plugin-dir` of a link gets the link in
     `CLAUDE_PLUGIN_ROOT`, and its hook runs the script by the link's path (Claude Code 2.1.345 on
     this Mac, 2026-12-11, a `claude -p --plugin-dir LINK` probe in the plan talk, question 4: the
     hook printed `root=/tmp/lem-probe-plugin/link`). So a live session's hooks and each plugin file
     it reads later follow `current`, as its `lem` does through the launcher; only what Claude
     Code read at the session's start (the hook list, the skill list, a text already in its
     context) stays of the older commit. The removal of old builds reaches no live session's
     plugin, since the link always names a whole build. A builder checks this once more on the
     Claude Code of its day and puts the version and the answer in the report; when it finds that
     Claude Code resolves the link, it stops there and says so, since decision 4 rests on it.
   - `LEM_PLUGIN_COMMIT`, the commit a session started on, comes from its launch line (decision 17
     of the task's log, the plan talk's question 4): `lem session open` resolves `current` once
     (`src/lem/app/sessions/opening.py:launch_line`) and `launch_words`
     (`src/lem/adapters/claude_launch.py`) puts `LEM_PLUGIN_COMMIT=COMMIT` beside `UNSET` and
     `LEM_TASK`, while `--plugin-dir` still names the link. `src/lem/hooks/session.py:keep_root`
     writes `LEM_PLUGIN_ROOT` as today and writes `LEM_PLUGIN_COMMIT` only where it is empty,
     from the link at that hook; it never writes over a value, at a compaction, a resume, a
     `/clear` or a fork. A launch line that does not go through `launch_words` (the plan talk's
     pair, the brainstorm's companion: `skills/lem/harness/claude-code/plan-talk.md` and
     `brainstorm.md`) sets `LEM_PLUGIN_COMMIT=` empty, so that it never takes the launching
     session's value. Its readers are the usage-error line of task 2 and the check of criterion
     3, which reads `LEM_PLUGIN_COMMIT` of a session opened after the merge, not the stage files
     the app gives (`src/lem/kernel/paths.py` reads the app's own files), nor `LEM_PLUGIN_ROOT`,
     which names the link in every session. A merge between the launch and Claude Code's own read
     of the link leaves the value one commit older than what the session loaded: its cost is a
     hand-over the session did not need.
   - A hook list stays as Claude Code loaded it at the session's start, while the hook script
     follows the link. A change that renames or removes a file under `hooks/` that `hooks.json`
     names breaks the hooks of each session open before it; such a change keeps the old file until
     the next release (raised by a persona of the panel, the plan talk's question 4).
   - `plugin_release` and the doctor's rows that read the plugin folder
     (`src/lem/cli/doctor/app_rows.py`, `src/lem/cli/doctor/hook_bin.py`) read the same folder.
   - Files: `src/lem/adapters/harness_claude.py`, `src/lem/cli/session/plugin_dir.py`,
     `src/lem/cli/doctor/hook_bin.py`, `src/lem/hooks/session.py`, `src/lem/adapters/claude_launch.py`,
     `src/lem/app/sessions/opening.py`, `skills/lem/harness/claude-code/plan-talk.md`,
     `skills/lem/harness/claude-code/brainstorm.md`.
6. **The documents.** The writer's task. Serves criterion 8.
   - `docs/update.md`: how this Mac runs `main`, `lem use main` and `lem use release`, what `lem
     version` prints for each, and that a merge from another machine or a release push reaches
     this Mac at the next merge here or at `lem use main`.
   - `AGENTS.md`, "A release": a release stays by hand on the owner's word; after the push of
     step 3, the session runs `lem use main` on this Mac; and the paragraph "An update installs
     that tag" says that this Mac runs `main` once its switch says so.
   - `docs/rulings/rulings.md`, the bullet "The app ships as a Homebrew program": its last
     sentence says that on a Mac that runs `main` the two versions never stop a command (the
     owner's yes to criterion 4 after card 1 of the criteria page, 2026-12-11).
   - Any other page of `docs/` that says the version guard always stops a command, or that a
     merge reaches no user on this Mac.

## Decisions of the plan

1. **The command is `lem use main` and `lem use release`.** It rests on criterion 6, which names
   no word; `use` is a new noun, and no noun of `lem help` has that name.
2. **The launcher is inside Homebrew's app, not a file of its own on the `PATH`** (obstacle 2,
   Lem's read O2a, here in another place). Homebrew's `lem` is the `lem` every session finds, and
   `hooks/run` starts Homebrew's `lem-hook` by its path, so one launcher there reaches every
   command and every hook (obstacles 12 and 14) with nothing written into the owner's home or his
   `PATH`. The cost: it reaches this Mac with the next release, which stays on his word; then he
   runs `lem use main` once.
3. **One folder for each commit and one link** (obstacles 6 and 16, Lem's read O6a): a command
   that starts during a move reads one whole build, old or new.
4. **The plugin of `main` comes from `--plugin-dir` on each task session's launch line**
   (obstacle 13, O13b). O13a, a local-path marketplace, would load the plugin from the source its
   `marketplace.json` names, which criterion 7 keeps on the tag, and it writes into
   `~/.claude/plugins`. A session he starts himself with `claude` keeps the installed plugin;
   criterion 3 names task sessions. The folder is the link `current`, which Claude Code keeps as
   the plugin's root (the probe of task 5, question 4 of the plan talk), so a live session's hooks
   follow the newest whole build, as its `lem` does, and no removal of a build reaches them.
5. **The guard is silent while the app is a build of `main`** (obstacle 1). His yes to criterion 4
   kept "also at a release commit" after card 1 told him it bends the ruling, so the ruling's
   words change (task 6) and no breaker trips.
6. **The move follows a merge of Lem on this Mac and `lem use main`, and no timer looks at
   `origin/main`** (obstacles 4, 5 and 15; Lem's read was O4a). Without a timer, a release push or
   a merge from another machine reaches this Mac at the next merge here or at `lem use main`, and
   with the guard silent nothing stops meanwhile; a timer would add a fetch to the server's loop
   every few minutes for that case. The release steps get `lem use main` (task 6).
7. **The way back lists no tasks, and a key that `main` added can go** (obstacles 3 and 17;
   question 1 of the plan talk). A task begun on `main` and one begun on the release name the same
   release, so nothing tells them apart without a new record key, which takes two releases. Two
   cases follow on the way back. A record the release cannot read takes the repair path that
   exists (`skills/lem/stages/record.md`). A record it can read, it writes whole at its next save,
   and a key that a build of `main` added after the release goes with that save: `forms.refusal`
   lets it through, since the task began on the same release (`src/lem/store/forms.py:refusal`).
   That is the gap of the backlog item
   `docs/backlog/a-whole-record-write-of-the-release-before-drops-the-keys-it-does-not-know.md`
   (`worth: later`), which each update has today in the window before the new server; the way back
   holds it open while this Mac runs the release. The plan takes that cost: the way back is for a
   `main` that faults, criterion 6 needs it to work whatever is open, and a guard against it would
   need the record key above. `lem use release` says it in its `say`: the open tasks may lose a key
   that `main` added, and the backlog item names the gap.
8. **The switch decides which install serves the board** (obstacles 8 and 9, in place of a
   compare of commits), and every stop of the server waits for its merges (obstacle 10, O10a),
   at the stop route that each stop passes, not in one caller of it (question 2 of the plan
   talk). A server of an install the switch does not name runs no merge from its start and hands
   over at once (decision 16 of the task's log).
9. **The main checkout keeps following `origin/main`** (obstacle 7, O7a), as his direction "a
   checkout of its own" asks.

## What this plan will not verify

- The whole path on this Mac (a merge, then the board and a new session on the new commit) needs
  Homebrew's app to carry the launcher, which comes only with a release, the owner's word. The
  builders test it with a made-up installed layout and a throwaway home folder.
- Another machine's view (criterion 7) is held by what does not change: no merge writes the
  version, the tag or the marketplace entry, and `tests/release/test_version.py` still checks that
  the entry clones the tag.

## Plan talk

Who argued the plan:

- Reviewer: Codex, seat `codex/gpt-6.2-sol:high` from `.lem/settings.toml`; its pane's status line
  showed `GPT 6.2 Sol high`. Another model family than the defender.
- Defender: Claude Code; its pane's status line showed `Opus 5.5 high`.

Seven turns, within the bound of 4 × 10 + 2 = 42. The turns are in `talk-turns.md` of the task
directory.

The list, as the reviewer gave it:

1. **Decision 7: a save of the release drops a key that `main` added.** Repaired in 8d66dfad9:
   decision 7 names the second case and its backlog item, and `lem use release` says it. Held
   twice: a design choice. The plan: the way back takes that loss, which the backlog item
   `a-whole-record-write-of-the-release-before-drops-the-keys-it-does-not-know.md` holds today in
   each update's window (cite: decision 7, `src/lem/store/forms.py:refusal`). The reviewer: the
   two-release rule guards the read, not a value a task already has, and the way back keeps that
   window open as long as the owner runs the release; a record of 0.4.30 on Homebrew 0.4.29 waits
   for the owner (`src/lem/app/tasks/repair_reads.py:shown_of`,
   `skills/lem/stages/record.md:62-63`). Taken by `stages/plan.md`, step 5: decision 13 of the task's log, by the gate (cheap): A, decision 7 as it stands.
2. **Decision 8: the wait for the board's merges sits in one caller of the stop.** Repaired in
   7ca0a7f3a, a change of decision 8 (root): every stop waits at the stop route, one lock with
   `memory.start_merge`, and on a Mac with a switch only the named install replaces. Held twice:
   a design choice. The plan: an unnamed server that a late `serve ensure` starts (the stale path
   of `ensure.kept`, an empty port in `ensure.managed`) hands over at its own look, every 5 seconds
   (`src/lem/board/handover.py:28`). The reviewer: that server can start a merge before its first
   look, and the hand-over waits for it, so the look bounds nothing; the rule must cover
   `ensure.kept`'s stale path and the empty port. Taken by `stages/plan.md`, step 5: decision 16, by the dialectic (no break), after both personas chose the look at the start: task 4 gains it.
3. **Decision 5: `lem use` and a removed command word in a live session.** Repaired in e3924e4bc:
   `use` answers whatever the versions and starts the board in its own process; a Click usage
   error in a session of an older commit names the hand-over; task 2 lists each change of the app.
   Held twice: a design choice. The plan: the hand-over is how "The task runs on" is met today
   (`docs/update.md`, "A live task at an update"), and criterion 4 bars a `version` refusal,
   which does not come. The reviewer: `lem use main` in the Homebrew process starts Homebrew's
   board (`src/lem/board/start.py:command`), and in criterion 4's case the next command still
   fails, then stops for a hand-over (`docs/update.md:44-55`). Taken by `stages/plan.md`, step 5: decision 14, by the personas (2 of 2): B1, task 2 as it stands.
4. **Decision 4: which plugin a live session holds through the link.** Repaired in 12f37ebb6, with
   a probe in place of task 5's open measurement: Claude Code 2.1.345 keeps the link as
   `CLAUDE_PLUGIN_ROOT`, and `keep_root` writes `LEM_PLUGIN_COMMIT`. Held twice: a design choice.
   The plan: the stamp gates one hint line and criterion 3's check at a session's first start. The
   reviewer: `keep_root` runs again at `compact` and can stamp B over A, and a move before the
   first hook stamps B at a first start, so the check cannot prove which hook and skill lists
   Claude Code loaded (`src/lem/hooks/session.py:answer, keep_root`). Taken by `stages/plan.md`,
   step 5: decision 17, by the dialectic (no break), after both personas chose C3: the stamp comes from the launch line (task 5).
5. **Task 1: the first clone's URL.** Repaired in 7176fe118: `repository` of the app's own
   `plugin.json`, the one manifest the wheel carries (`pyproject.toml`, the wheel's
   `force-include`). Settled, closed; settled by the two, not checked by the review.
6. **Decision 9: a merge still moves the owner's clean main checkout.** Refuted twice, no repair:
   a design choice. The plan: criterion 5's rule is that the main checkout reaches no session; the
   owner's interview question was "Which checkout does this Mac run?", where Lem's recommendation
   gave the why "a branch or an edit in the main checkout would reach every session" and he picked
   it with no why of his own (`ask-interview-2.md:10-16`; the panel's brief check found that the
   talk had called it his), and the
   follow is today's step (`src/lem/app/landing/merged.py:followed`). The reviewer: the approved
   words say "only Lem's own checkout of `main` moves" (`criteria.md:13`), and `followed` moves the
   owner's clean `main` checkout too. Taken by `stages/plan.md`, step 5: decision 15, by the personas (2 of 2): D1, decision 9 as it stands, read as card 7's O7a.
7. **Decision 3: a retry after a stopped build.** Repaired in 955149055: the mark `built`, written
   last after `uv sync --locked` exits 0; a folder without it is made again. Settled, closed;
   settled by the two, not checked by the review.
8. **Decision 6: what counts as a merge for the move.** Repaired in ff6ae8a61: only a merge whose
   `destination` is `main`; a refused text edit leaves the step due, and the move comes with its
   next try (`merge_text.edited`, `forge_book.failed`). Settled, closed; settled by the two, not
   checked by the review.
9. **Decision 2: the check of another `lem` first on the PATH.** Repaired in 84d902248: in a
   build of `main`, the release's `lem` counts as the build's own command for
   `hooks/other.py:other_lem` and the doctor's `lem_row`. Settled, closed; settled by the two, not
   checked by the review.
10. **Task 3: where a failed move is seen.** Repaired in 5bbab8ff9: `main/moved` in Lem's home
    folder, a board problem while it holds a failure, and `moved` in `lem version`; never the
    merge's `left_behind`. Settled, closed; settled by the two, not checked by the review.

Each mechanism a repair added, with the decision it sits on and the reviewer's word:

- The stop route's refusal while a merge thread runs, and its lock with `memory.start_merge`
  (question 2): decision 8, which rests on card 10 (O10a) that the owner approved; at the cause,
  then held twice.
- The rule that only the named install replaces another (question 2): decision 8; at the cause,
  then held twice.
- The usage-error line of a session of an older commit (question 3): decision 5, which rests on
  criterion 4; a layer over decision 5, held twice.
- `LEM_PLUGIN_COMMIT` (question 4): decision 4, which rests on card 13 (O13b) and the probe; a
  layer over decision 4, held twice.
- The mark `built` (question 7): decision 3, which rests on card 6 (O6a); closed, a layer over
  decision 3.
- The destination's check (question 8): decision 6; closed, at the cause.
- The release's `lem` as the build's own command (question 9): decision 2, which rests on card 2
  (O2a, here in another place); closed, a layer over decision 2.
- `main/moved` and its board problem (question 10): the decision that a failed move does not stop
  the landing, which rests on existing code, `src/lem/app/landing/merged.py:followed`; closed, a
  layer over that decision.

Raised, not argued: none. Refused as unpriced: none.

Two questions named one decision: question 3's board part rests on decision 8, which question 2
named.

What changed in the plan, by task:

- "How it works": the clone's URL (question 5); the mark `built` of a build (question 7).
- "How it holds the load": a session's plugin names the link, not a build (question 4).
- Task 1: the mark `built` in the move (question 7); the two cases of `lem use release`'s say
  (question 1).
- Task 2: the PATH check in a build of `main` (question 9); `use` unchecked and in-process
  (question 3); the usage-error line and the list of each change of the app (question 3).
- Task 3: a merge into `main` only, and a refused text edit (question 8); `main/moved` and its
  board problem (question 10).
- Task 4: the replace rule by the switch alone, and the wait at the stop route (question 2).
- Task 5: Claude Code keeps the link, and `LEM_PLUGIN_COMMIT` (question 4).
- Decisions 4, 7 and 8 (questions 4, 1 and 2).

The ladder of the five design choices (`stages/plan.md`, step 5), after the talk:

- Gate: question 1 cheap; questions 2, 3, 4 and 6 held. The judges added an option to questions
  2, 3 and 4; the question files are in the task directory, `ladder/`.
- Personas: the developer and, for these questions, the engineer who builds the next change of
  Lem, on Opus only (one model family). Their brief was checked by a fresh Opus agent and
  corrected in 13 sentences before they read it. Panel:
  `.lem/state/panels/2026-12-11-fresh-lem-after-each-merge/`.
- Dialectic: questions 2 and 4, where both personas chose against the plan; no break in either.
  Decisions 16 and 17 make the pull request not green; the owner reads them there.
- Not added, unpriced: a board problem for a server of an unnamed install whose hand-over finds
  no installed `lem` (today a line of the server's log, `src/lem/board/handover.py`), a side note
  of the dialectic of question 2.
- Criterion 5 is read as card 7's O7a in decision 15: the main checkout reaches no session, and
  its follow stays. The judge of question 6 noted that the criterion's words "only Lem's own
  checkout of `main` moves" read the other way; the review before the pull request reads this as
  a claim.
