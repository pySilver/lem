# The owner's files have their tests

careful: yes, because the task writes the tests that hold topic 4 (the owner's own files) and a new test that cannot fail lowers the bar of topic 1 ("A pull request says green when it should not"); task 1 also changes how `lem settings set` writes a linked file.

## Acceptance criteria

Size: full, because it writes the tests of thirteen areas and the browser set of the merged list (`.claude/reviews/2026-12-08/minimal-suite/merged-list.md` of the main checkout), in fourteen parts.

1. Each kept row of area 8 (C126 to C139, with the input X029, and X047) has one test that fails when its rule breaks, or a kept test that holds it, named in the part's report: `lem settings set seats.reviewer codex/gpt-6.2-sol:high --local` keeps the owner's comments and his other keys in `.lem/settings.local.toml`, and that test goes red when the set writes the file anew.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/cli/test_uninstall_guards.py::test_a_task_opened_after_the_recheck_keeps_its_state_and_lems_home` in `tests/unit/cli/test_uninstall_guards.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_filing_names.py::test_a_backlog_folder_that_leads_out_of_the_worktree_gets_no_item` in `tests/unit/landing/test_filing_names.py`
2. When `.lem/settings.local.toml` is a link to `~/dotfiles/lem.toml`, a `lem settings set` call changes `~/dotfiles/lem.toml` and keeps the link.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/test_set.py::test_a_set_through_a_linked_local_file_writes_its_target_and_keeps_the_link` in `tests/unit/settings/test_set.py`

## How it works

Area 8 of the merged list has fourteen rows and two inputs. The suite after the deletion of
2026-12-08 still holds five rows. The others get a new test, and two of them a fix of the code.

| Row | The rule | Held by |
| --- | --- | --- |
| C126 | `set --local` from a worktree writes the main checkout's local file | kept: `tests/unit/settings/test_set.py::test_set_local_from_a_tasks_worktree_writes_the_main_checkouts_file` |
| C127 | a set keeps his comments and other keys; a wrong result is refused and the file keeps its bytes | kept for the refusal: `::test_a_wrong_value_already_in_the_file_is_refused_and_the_file_stays`, `::test_set_refuses_a_value_its_key_does_not_take_and_writes_nothing`; new for criterion 1's example, task 1 |
| X029 | back to the default removes only a file that holds Lem's line alone | kept: `::test_default_takes_the_line_out_and_keeps_every_other_line_as_written`, `::test_a_file_left_with_nothing_but_lems_line_goes` |
| C128 | a set on a linked settings file keeps the link | new, task 1, with the fix (criterion 2); red on the base |
| C129 | a home or state folder with files and no marker is not claimed and gets no write | new, task 1 |
| C130 | `lem init` refuses an existing team file and leaves its bytes | kept: `tests/unit/settings/test_init.py::test_init_refuses_a_settings_file_that_exists_and_changes_nothing` |
| C131 | `lem init` keeps his `.lem/.gitignore` lines | new, task 2 |
| C132 | `lem init` refuses a `.lem` that links outside the checkout | kept: `::test_init_refuses_a_lem_folder_that_leads_out_of_the_checkout` |
| C133 | `lem uninstall` takes out only Lem's exact allow rules | new, task 3 |
| C134 | `lem uninstall` refuses while a task is open, unless `--force` | new, task 3 |
| C135 | after his No, or with no terminal, it removes nothing | new, task 3 |
| C136 | it refuses when a task started after the preview | new, task 3, with the fix of a task opened after the recheck (decision 7) |
| C137 | it keeps task data; with `--force` an open task's worktree, branch and state stay; a failed removal keeps the state | new, task 3, with the fix of a failed emptying of the worktrees folder |
| C138 | a settings import keeps his newer choice and the old file until the new one is written | new, task 2 |
| C139 | the cast setup refuses a `.lem/personas` that is not empty | kept: `tests/unit/addons/outside/test_cast.py::test_index_only_and_invalid_settings_are_refused` |
| X047 | a filed item with an absolute path or `..` is refused, and each item is written under the worktree (ACT-13) | new, task 4: the agent's path refused, the name's construction, and the folder checked once before the write (decision 3) |

Criterion 2 as one run:

1. `.lem/settings.local.toml` of the checkout is a link to `dotfiles/lem.toml` in another folder, which holds `# Mine` and `[seats] merger = "claude/opus:low"`.
2. The owner runs `lem settings set seats.reviewer codex/gpt-6.2-sol:high --local`.
3. `.lem/settings.local.toml` is still a link to the same target.
4. `dotfiles/lem.toml` holds `# Mine`, the merger's line and the new reviewer's line.
5. Today the set renames a new file over the link: the link is gone and the dotfiles file is unchanged, so the test is red on the base.

```mermaid
flowchart TD
  A["The owner sets a value"] --> B{"Is the settings file a link?"}
  B -->|"no"| C["The file is written whole, as today"]
  B -->|"yes"| D{"Does the link end at a file whose folder exists?"}
  D -->|"yes"| E["The target is written, the link stays"]
  D -->|"no: a broken link or a loop"| F["Refused, nothing is written"]
  D -->|"yes, but it is the team's file"| F
```

## How it holds the load

The approval's load is the whole feature's: about 159 new test functions, and the six fast levels
of a landing in their time on main plus 1 to 2 minutes. This part adds about 15 functions
(unmeasured estimate), all at the unit level in `tmp_path`, with no Claude Code, `gh` or agterm,
and no `sleep`. The one process of git is in the cases of task 2: `setup.initialized_in` reads
origin with one `git config --local --get remote.origin.url` (`origin.origin_url`), which a
folder with no repository answers with nothing; every other case has no `git`. Each builder reports the time of the files it runs.

## Tasks

1. **The settings files and Lem's folders.** Serves criteria 1 and 2, rows C127, C128 and C129.
   Files: `tests/unit/settings/test_set.py`, `src/lem/settings/edit.py`, and a new
   `tests/unit/settings/test_owned_folders.py` for C129.
   - C127: criterion 1's example. The local file holds a comment line of his, a comment at the
     end of a line, and another key (`[seats] merger`); `seats.reviewer` is set; the test asserts
     the whole text: his lines byte for byte, then the new line. A writer that dumps the parsed
     document anew (a `tomllib` read and a plain write) loses the comments, and the builder shows
     that red once by that change.
   - C128: the run of "How it works", first red on the base, then the fix of decision 1. Two more
     cases: a `default` that leaves only Lem's line in a linked file writes that text into the
     target and keeps the link (no unlink); a broken link and a link loop are each refused with a
     code, and the target's folder and the link stay as they were; a local file linked to the
     checkout's `.lem/settings.toml` is refused, and the team's file keeps its bytes.
   - C129: `lem.kernel.folders.home_marked` and `lem.store.guard.writable` on a folder with a file
     of his and no marker: each refuses with `old-state`, and the folder holds his one file with
     its bytes. Read the two functions first; when another call claims a folder (the first task of
     a state folder, the first write of a home), it takes a row too.
2. **The init and the import.** Serves criterion 1, rows C131 and C138. File:
   `tests/unit/settings/test_init.py`. Both rows go through `setup.initialized_in` with a named
   `base`, the step that `lem init` runs under its lock, never through `setup.ignored` alone: an
   init that skips `ignored`, or that removes the old file before it writes the new one in
   `written`, makes them red (question 7 of the plan talk).
   - C131: `.lem/.gitignore` holds his comment and his own line beside one of Lem's lines;
     `lem init` keeps his lines in their order and adds only Lem's missing lines, each once.
   - C138: the old team file (`places.LEGACY_TEAM`) and a new team file with his newer choice:
     the import keeps his choice, and when the write of the new file fails, both files keep their
     bytes; a second run then ends the import and removes the old file.
3. **The uninstall.** Serves criterion 1, rows C133 to C137. Files: a new
   `tests/unit/cli/test_uninstall_guards.py`, `src/lem/cli/uninstall/repos.py`.
   - C133: a settings file with Lem's two allow rules, near misses of his (`Bash(lem helper *)`,
     another `Read` under the plugin), a `deny` list and a key of his: only Lem's two exact rules
     go, the rest stays equal.
   - C134: through `found.gathered`, the read that `command.run` makes before its question, with
     Lem's home in `tmp_path` listing one repository that holds an open task and a stub of git:
     without `force` it refuses `uninstall-open-tasks` before any question; with `force`, and
     the environment's home folders in `tmp_path` too, it gives the repository with its open task
     named. A `gathered` that no longer calls `repos.guarded`, or that passes `force=False`
     always, makes one of them red (question 4 of the plan talk; the gate's decision 1). Read
     the calls of `gathered` outside `report.tried` first (`look.looked`, `rules.own`,
     `cronn.jobs_file`, `temp_pages.folder`): one that reads the real home gets its environment
     variable in `tmp_path`, or a patch of that one call.
   - C135: with no terminal, and after his "no", the run refuses and the removal is never called.
   - C136: two windows. A task that opens between the preview and the owner's answer: `run`
     refuses with `uninstall-changed`, nothing removed. A task that opens after that recheck,
     while the board, the plugin and the allow rules go (a record written into the state between
     `found.unchanged` and `repos.cleaned`, with the answer `all`): `cleaned` keeps that
     repository's state and records a failed step with `uninstall-changed`, so Lem's home and its
     list of repositories stay and the run ends `uninstall-incomplete`. The second case is red on
     the base; the fix is decision 7.
   - C137: `repos.cleaned` keeps the task's state in four cases: no removal asked, an open task
     under `--force`, a worktree removal git refuses, and a file of his that is in the worktrees
     folder when `computer.emptied` runs. No branch is deleted in any case. The first three are
     green on the base and guard its check of `report.failed`; only the last is red on the base
     (`computer.emptied` fails after that check, and the state still goes), and the fix is
     decision 2 (question 5 of the plan talk).
4. **The path of a filed item.** Serves criterion 1, row X047. Files: a new
   `tests/unit/landing/test_filing_names.py`, `src/lem/app/landing/filing_commits.py`. Three
   cases, one for each place where a path enters (decision 3):
   - the agent's path: `filing_flags.same_of` with `--same r1.1=/etc/x.md`, `r1.1=../x.md` and
     `r1.1=docs/backlog/../../x.md` refuses each with `same`, since none is a key of
     `shelf.held()`; a `same_of` that takes any path makes it red;
   - the name: for defects whose title and `where` hold `/`, `..`, an absolute path and a
     backslash, each name `lem.model.landing.item_names.names_for` gives is one plain file name
     (no separator, not `.` or `..`), and the `Write` that `filing_place.itemized` gives has the
     path `docs/backlog/NAME.md` under `lem.app.landing.backlog.FOLDER`; a `names_for` that keeps
     the title's `/` makes it red;
   - the folder: a worktree whose `docs/backlog` is a link to a folder outside it: `wrote`
     refuses with `backlog-path` before its first write, and the outside folder gets no file.
     Red on the base, where the file is written and git then refuses its `add`.

## Decisions

1. **The set writes through a link to its target and never removes a link.** It reads
   `os.readlink` with `Path.resolve(strict=True)`, writes the target with the same whole write and
   lock, and refuses with its own code a link it cannot follow (a loop, or a target whose folder is
   not there), before anything is written. It also refuses, before anything is written, a link
   whose target resolves to the checkout's team file (`places.TEAM`): the module's own contract
   says that nothing writes the team's file, and a write through such a link would replace it
   (question 1 of the plan talk). The failure it prevents: a local set rewrites the team's
   committed file. Its input: `.lem/settings.local.toml` linked to `.lem/settings.toml` that holds
   only a valid `[seats]` table, which both scopes accept, so `loaded_with` passes it. Realistic
   here: rarely, as an owner's mistake, but nothing else stops it. Without it, the set leaves the
   team's file changed in the working tree for the next commit. It sits on this decision (the
   write through a link), which rests on criterion 2, and reaches one comparison in the set and
   one case of task 1. A link to the home or machine file is not refused: each is the owner's own
   file, which he chose to share with this place, while the team's file is everybody's and goes
   through a commit. The candidate of 2026-12-10 (efdbb8b1e) also made the missing folder with `mkdir` and added a lock on the target's folder; both are left out: a
   `mkdir` in a folder of his is a write that nobody asked for, and the folder lock guards an input
   nobody showed (the read of 2026-12-10, D2 and D3). The fix of defect f of the task
   `owners-settings-files-kept-whole` is this one; the first of the two tasks to land carries it.
2. **A failed emptying of the worktrees folder keeps the repository's state.** `repos.cleaned`
   already keeps the state when `git worktree remove` or the prune failed (its check of
   `report.failed`); it then runs `computer.emptied`, and removes the state even when that step
   failed. It counts that step too: the state goes only when no step of its repository failed,
   and is named as staying otherwise, as the candidate 098494282 does. Without it the state of
   the tasks goes while the worktrees folder still holds a file of his (question 5 of the plan
   talk).
3. **X047 is held where each path enters, and the write checks its folder once.** Every path a
   filing writes is `FOLDER/` and a name from `names_for`, and the `--same` path of an agent
   only picks an item that is already on the shelf (`filing_flags.same_of`, `shelf.held()`): a
   test holds each of the two. The text of a path is not the whole rule: the row's source,
   ACT-13 (`.claude/reviews/2026-12-08/minimal-suite/fable-report.md`, line 131), says each item
   is written under the worktree, and a `docs/backlog` committed as a link to a folder outside
   the worktree makes a plain name land outside it (question 3 of the plan talk). So
   `filing_commits.wrote` resolves `worktree / FOLDER` once, before its first write, and refuses
   with `backlog-path`, writing nothing, when it is not inside the resolved worktree. The
   failure it prevents: an item file left outside the repository, which git then refuses with
   "beyond a symbolic link". Its input: a project whose backlog folder is a committed link out
   of the checkout. Realistic here: rarely; no project is known to do it (unmeasured). Without
   it, a file stays in that outside folder and the round stops on git's words. It changes this
   decision, which first said that production never makes such a path, and rests on ACT-13; it
   reaches `wrote` and one case of task 4. The candidate's `destination` checked each path; one
   check of the folder is enough, since the name test holds that each name is plain.
4. **A row that a kept test holds gets no new test.** The table names it, and the report repeats
   it. The criterion allows it. C139 is one: the kept cast test gives `.lem/personas` a
   `README.md` of his, calls `setup.init`, checks the refusal and the file's bytes, and
   `setup.occupied` refuses any folder that is not empty (question 6 of the plan talk).
5. **No guard of `docs/rulings/history.md` moves.** The two guards this area touches
   (`test_init.py::test_the_file_init_writes_holds_every_key_of_the_teams_file`,
   `::test_path_gives_one_absolute_path_from_any_folder_of_the_checkout`) stay by their name, as
   do the guard `test_set.py::test_set_local_writes_a_whole_seat_and_says_where_it_comes_from`.
6. **The candidate's code is read, not copied whole.** A builder takes a test of 098494282 only
   where it holds its row and fails on a break of its rule, and writes it into the area's file.
7. **The removal of a repository's state reads its open tasks again, just before.** `repos.cleaned`
   reads the open tasks of `repo.state` (`tasks.every`, as `repos.read` does) right before
   `computer.removed(repo.state, ...)`, and when they differ from the preview's `repo.open` it
   keeps the state and records a failed step with `report.fail` and the code `uninstall-changed`,
   the code `command.run` gives the same event before the removal (question 2 of the plan talk;
   the gate's decision 3, against a state only named as kept, which would let
   `command.removed` remove Lem's home and its list of repositories and end as a success). Lem's
   home then stays, the run ends `uninstall-incomplete`, and the next run finds the new task. The failure it prevents: the
   owner's `all` was given for the tasks he read, and a task opened after the recheck of
   `command.run` loses its record and handoff with the state. Its input: a `lem new` in another
   session, or a scheduled night through cronn (the uninstall names the cronn jobs and does not
   remove them, `cronn.left`), while the uninstall stops the board and removes the plugin.
   Realistic here: rarely, but the scheduled night is a real job of this machine. Without it, a
   task's record goes with no consent for it. It sits on existing code, the one recheck of
   `command.run` before `removed`, not on a decision of this plan, and reaches `cleaned` and one
   case of task 3. It narrows the window to the read and the removal; a task that opens between
   those two is outside this plan.

## What it will not verify

- The preview of `lem uninstall` and a marketplace of another source (defect g): the task
  `owners-settings-files-kept-whole` holds them.
- That a set through a link holds when two writers race on one target through two links: the
  lock is the link's file lock, as for a plain file.

## Plan talk

Who argued the plan:

- the reviewer: Codex, model GPT 6.2 Sol, effort high (its pane's status line), the seat
  `codex/gpt-6.2-sol:high` of `.lem/settings.toml`; another family than the defender;
- the defender: Claude Code, model Opus 5.5, effort high (its pane's status line).

Seven turns (the bound is 4 × 7 + 2 = 30). The list, as the reviewer numbered it:

1. **Can a local set write the team's file?** Design choice. The repair (8c0741b57, ac6ed786e)
   refuses a link to the checkout's team file, a layer over decision 1, which rests on criterion
   2. The reviewer held it: a link to `machine.toml` that holds only a comment passes the check of
   `settings/edit.py:loaded_with`, the set writes `[seats]` there, and the next read refuses that
   file (`settings/places.py:TABLES`). Positions: decision 1 as it stands, a refusal of a link to
   the team's file only (cite: the module's contract, "Nothing writes the team's file"), against a
   refusal of a link to any other of Lem's settings files (cite: `TABLES`, `reading.py:source`).
   Decided by the gate, `cheap` (decision 2 of the task's log): decision 1 stands, the team's
   file only; a later reversal costs one comparison and one case, and the machine case fails
   loudly on the next read.
2. **Which part of the interval after the preview does the C136 test cover?** Design choice. The
   repair (59b2e435d, a9fabf02a) added decision 7, a layer over the one recheck of
   `command.run`. The reviewer held it: `Report.stays` records no failure, so `command.removed`
   removes Lem's home with its workspace list and `report.ended` says success. Positions:
   decision 7 as written, the state named as kept (cite: `repos.cleaned`, which names a kept
   state this way), against a failed step, so that the home stays and the run ends
   `uninstall-incomplete` (cite: `report.py:Report.fail`, `ended`, `command.py:removed`).
   Decided by the gate, `checkable` (decision 3 of the task's log): a failed step, by the owner's
   rule "fail loudly, no silent fallbacks".
3. **What makes the generated path stay in the backlog folder on disk?** Settled: decision 3
   changed at the root (b9ba8934c), after a refutation that held. Tests at the agent's path
   (`filing_flags.same_of`), at the name, and one check of the folder in
   `filing_commits.wrote` before its first write (cite: ACT-13, `fable-report.md` line 131).
   Settled by the two, not checked by the review.
4. **How does a direct test of `repos.guarded` prove the uninstall calls it?** Design choice. The
   repair (108f5978a, f3efafe83) moved the case without `force` into `found.gathered`. The
   reviewer held it: a `gathered` that passes `force=False` in both cases keeps both planned
   cases green. Positions: the force case as a call of `repos.guarded` (cite: the rest of
   `found.gathered` reads Claude Code's and cronn's files), against a force case through
   `found.gathered` (cite: `found.py:gathered`, AGENTS.md "Checks": a test fails on a mutation
   that breaks its rule). Decided by the gate, `checkable` (decision 1 of the task's log): both
   cases through `found.gathered`.
5. **Which C137 case fails on the base?** Settled (189bd83b6): only a file of his in the
   worktrees folder at `computer.emptied` is red on the base; decision 2 now counts that step
   (cite: `repos.py:cleaned`, `report.py:Report.step`). Settled by the two, not checked by the
   review.
6. **What does the new cast test catch beyond the kept case?** Settled (c755740d7): the kept test
   `test_cast.py::test_index_only_and_invalid_settings_are_refused` holds C139, and task 2 drops
   it. Settled by the two, not checked by the review.
7. **How do C131 and C138 run the init path, and is it free of git?** Settled (8f239fc78): both go
   through `setup.initialized_in` with a named base, and the load section names its one
   `git config` process (cite: `setup.py:written`, `origin.py:origin_url`). Settled by the two,
   not checked by the review.

Mechanisms a repair added:

- the refusal of a link to the team's file (question 1): a layer over decision 1, which cites
  criterion 2; held, a design choice;
- decision 7, the read of the open tasks before a state goes (question 2): a layer over the
  recheck of `command.run`, existing code; held, a design choice, which the gate settled as a
  failed step;
- the check of the backlog folder in `filing_commits.wrote` (question 3): at the cause, on
  ACT-13.

No question was raised after the first turn, and no addition was refused as unpriced.

What changed in the plan: task 1 has the case of a link to the team's file (1); task 2 has no
C139 case, and C131 and C138 run through `setup.initialized_in` (6, 7); task 3 has C134 through
`found.gathered`, C136 in two windows, and C137 with one red case (2, 4, 5); task 4 has three
cases and a change of `filing_commits.wrote` (3); decisions 1, 2 and 3 changed and decision 7 is
new; the load section names the git process of task 2 (7).

Agreement carries no authority: the review before the pull request reads each settled position
as a claim.
