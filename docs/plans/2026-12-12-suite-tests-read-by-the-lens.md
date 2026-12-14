# The tests of the new suite read by the lens of a break worth catching

careful: yes, because the read removes tests and so reaches four of the owner's topics: "A pull request says green when it should not" (the bar goes lower when a test goes), "A change bends a ruling of the owner" (the suite's new guards of `docs/rulings/history.md`), "The landing lets through a change that should not land" (the landing level runs the cut suite) and "A criterion's test is taken as its proof when it is not" (the deliberate breaks are the proof that the kept tests still fail).

## Acceptance criteria

Size: full, because the read decides, for each of the 194 test functions that the new suite added to `main`, whether it stays, and proves the kept ones with deliberate breaks.

1. Each of the 194 tests that the new suite added gets one line in a list that the pull request links: kept, with what it protects (a listed risk area, the rule that an older release still reads new files, or one of the owner's recorded rules), or removed, with why.
   1. The suite's commit `887ac9dae` added 194 functions to `tests/`, by the AST count of `def test_*` against its parent.
   2. `tests/unit/store/test_release_pair.py::test_release_pair` reads three records that Lem 0.4.29 wrote.
   3. Its line says "kept: two-release rule".
   - no test: the read's record, `docs/plans/2026-12-12-suite-tests-read-by-the-lens/record/`, which `check_record.py` beside it holds (exit 0, 192 lines, one for each of the 191 functions of `inventory.tsv` and for the one test of `after.tsv`: 167 kept, 25 removed, of which 4 are `removed: by main in 9eae02268`, the tests that main's own change took out or wrote again under another name before the branch was rebased onto it); the suite's commit added 191 functions, not the 194 this criterion names (the plan talk, question 2); a list for the pull request reaches no topic of Lem's code
2. A test that `docs/rulings/history.md` names as a ruling's guard stays, or is removed only in a commit that names its replacement on its line; `test_green_gives_the_keys_of_each_input` (the guard of the ruling on the lowered green bar) stays, and `tests/unit/guides/test_rulings.py` passes on the branch.
   - no test: `tests/unit/guides/test_rulings.py` holds it and passes on the branch (`tests/unit/guides`, 8 passed); `test_green_gives_the_keys_of_each_input` is `kept: guard of history.md` in the record
3. A suite test that reads a record of the release before stays, by the two-release rule, whatever else it asserts.
   - no test: each suite test that reads a record of the release before is `kept: two-release rule` in the record (4 lines), which `check_record.py` counts
4. Each of the ten main screens of Lem's web board keeps at least one browser test; a new-suite test that is a screen's only browser test stays, and any extra browser test for a screen is judged by the same rule as every other test.
   - no test: task 4's read kept one case for each main screen that no case from before the suite reaches (6 lines `kept: main screen`); the browser level collects 13 cases on the branch (`measures.md`)
5. When a new-suite test catches only a break that another remaining test also catches, it is removed with the reason 'the same break as TEST', and at least one test that catches that break always stays.
   1. A suite test and a test that was on `main` before the suite fail on the same break.
   2. The test from before the suite stays, since this task does not read it.
   3. The suite test's line says "removed: the same break as" and names the other test.
   - no test: each `removed: the same break as` line names, for each break, a test that remains and fails on it; `check_record.py` checks each named test is kept or from before the suite, and `breaks.md` holds the runs
6. For each risk area, and for the old-release rule, that a kept new test protects, the builder breaks the code on purpose at least once, sees a kept test fail, and undoes the break so that nothing under `src/` changes; the pull request lists each break as the area, the file and line, the failing test and the last line of its output.
   1. A builder makes the write of a task's record drop the key `went_on`.
   2. `tests/unit/store/test_release_pair.py::test_release_pair` fails.
   3. The builder reverts the line, and the pull request lists the break under the two-release rule.
   - no test: `breaks.md`, its first table, with each break's part, file and line, the test that failed and the last line of its run; criterion 6's case is the break of `src/lem/store/tasks.py` that drops `went_on`, which `tests/unit/store/test_release_pair.py::test_release_pair` fails; `git diff --quiet 604181197 HEAD -- src skills agents .claude-plugin hooks` exits 0, 604181197 being the base the branch was rebased onto last, the pull request's base
7. If, after the cut, a deliberate break in an area that a new-suite test used to protect makes no remaining test fail, the removed test that catches it is restored before merge; an area that no test of the new suite ever caught is listed in the pull request as unprotected, and no new test is written for it.
   - no test: `breaks.md`, "The parts that no kept test fails on": each of those breaks ran with every test of the suite (on 7811bf627, whose `tests/` and `src/` are those of `887ac9dae`) and failed no case that guards a topic, so no test came back, and each part is listed as unprotected; review 1 found fourteen cuts whose removed case alone failed on a break of its own, and each of those cases came back before merge (`breaks.md`, "The breaks of review 1"); review 2, the lens-holes read of 2026-12-13 and the breaks of the owner's decision 20 found more cut inputs that alone fail on a break of a topic, and each came back (f6bb4fb34; `breaks.md`, "The breaks of decision 20"); the rest of those breaks, run at d3e18dad7, and each one that no test there fails, run again at a969e85d9, found no other; review 1 of the branch rebased onto 001a4087b and the lens-holes check of its tip found five more cut inputs that catch a narrower break no kept case of the five fast levels fails, and each came back (`breaks.md`, "The breaks of review 1 after the rebase"); after the rebase onto 9eae02268, which wrote `tests/hooks/test_versions.py` again, the break of the row `older-plugin` of `test_the_line_names_the_half_behind_with_its_update` failed no kept case of the five fast levels, and the row came back (`breaks.md`, "The breaks after the rebase onto 9eae02268"); review 2 of the branch rebased onto 9277805515b and the lens-holes check of its tip found two more cut inputs that alone catch a break of a topic, the row `open` of `test_the_state_stays_when_its_task_data_is_kept_or_a_removal_failed` and `test_reconcile_a_merge_into_another_base_keeps_the_task_open_and_cleans_nothing`, and each came back (`breaks.md`, "The breaks of review 2 after the rebase"); the read of 12bdf8ec9, the branch rebased onto 7ccdaf2b9, which the review did not record (`reviews/review-3-of-12bdf8ec9.md` in the task directory), found two more cut rows that alone catch a break of a topic, `c023-the-text-before-the-recorded-change` of `test_a_plan_whose_criteria_are_not_the_approved_ones_is_refused` and `c013-must-fix-beside-a-stale-review` of `test_a_proposal_is_green_exactly_when_it_has_no_reason_key`, and each came back (`breaks.md`, "The breaks of the read of 12bdf8ec9"); review 3, of 74e134718 on the base 604181197, found two more, the rows `c007-carry-on-another-base` and `c007-carry-on-another-tip` of `test_a_review_covers_a_new_tip_only_by_a_carry_git_showed`, and each came back (`breaks.md`, "The breaks of review 3")
8. Each removed test carries its reason under `## The bar` of this plan, one line for each file, so that the review reads why it went.
   - no test: the lines under `## The bar` of this plan, one for each file whose cut stays, each name on it with its reason: no topic, or the same break as a test it names; a file that came back whole has no line
9. The full pre-merge check (`.venv/bin/python -I -B tests --level landing`) passes on the branch, linters included; a test helper module used only by removed tests is deleted with them, and one that a kept test imports stays.
   - no test: the landing's check runs `--level landing` on the branch; task 5 removed each helper that only removed tests used; the five fast levels pass clean at 49ef184aa, on the branch rebased onto 604181197, in a probe (`1777 passed`) (`breaks.md`, "The breaks of the read of 12bdf8ec9")
10. The backlog item `docs/backlog/the-tests-of-the-new-suite-read-by-the-lens-of-a-break-worth-catching.md` leaves the backlog in the branch, since this task is its whole work.
   - no test: the item's file is removed on the branch (b7f83e95d)
11. The pull request gives, for the base and the branch, the count of `def test_*` functions under `tests/` and the count of collected cases of each level, each with the command that gave it.
   - no test: `docs/plans/2026-12-12-suite-tests-read-by-the-lens/measures.md`, each count with its command, for 887ac9dae, for the pull request's base 604181197 and for the branch rebased onto it, at 49ef184aa, after the rows `c023-the-text-before-the-recorded-change` and `c013-must-fix-beside-a-stale-review` came back, and the unit level again at 107e23467, after the rows `c007-carry-on-another-base` and `c007-carry-on-another-tip` came back (1,011 functions against 1,032)


## How it works

Each of the 191 functions gets one line of the record, by these questions in this order. The first
answer that fits is its line. It is the chart of
`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching.md`, the lens the owner named, with one
change: a kept test of the last question may be one that was on `main` before the suite.

```mermaid
flowchart TD
  A["A test function the suite added"] --> B{"Does docs/rulings/history.md name it, or its whole file?"}
  B -->|"yes"| K1["kept: guard of history.md"]
  B -->|"no"| C{"Does it read a record of the release before?"}
  C -->|"yes"| K2["kept: two-release rule"]
  C -->|"no"| D{"Is it the only kept browser case of a main screen?"}
  D -->|"yes"| K3["kept: main screen NAME"]
  D -->|"no"| E{"Is it the last case of its level?"}
  E -->|"yes"| K4["kept: the one case of level NAME"]
  E -->|"no"| F{"Does a break that harms a topic make it fail?"}
  F -->|"no"| R1["removed: WHAT IT CHECKS, no topic"]
  F -->|"yes"| G{"Does another kept test fail on each such break, the tests from before the suite too?"}
  G -->|"yes"| R2["removed: the same break as TEST"]
  G -->|"no"| K5["kept: topic N, WHAT"]
```

The question "Does another kept test fail on each such break" reads every break of a topic that
the reader can name for the case, not the first one it finds (the plan talk, question 7): a case
goes as `the same break as TEST` only when each of its breaks makes another kept test fail, and
its line names each break with the test that catches it, in the form `removed: the same break as
TEST (BREAK); TEST (BREAK)` that task 1's check takes (the ladder's gate). A case that alone catches one of its
breaks stays, with that break in its line. So of the two C077 rows of
`tests/unit/store/test_store.py`, a stale revision in `src/lem/store/tasks.py::update` fails both,
and a read moved outside the task lock fails only
`row_c077_the_read_the_change_and_the_write_hold_the_task_lock`: that row stays for the lock.

Another test counts for that question only when it runs where the case runs (the plan talk,
question 9). The release level runs alone, at step 2 of "A release" in `AGENTS.md`, after the
version edit, and no landing or full run runs it (`tests/levels.py`). So for a case of
`tests/release/`, only another case of `tests/release/` counts:
`tests/release/test_version.py::test_before_names_the_previous_release_after_the_version_edit`
runs the same row as `tests/unit/store/test_release_before.py::test_release_before`, and only
the release case runs after the version edit, so it does not go as the same break as the unit
case.

A test is kept for a topic when its reader can name one change of the code under `src/` (or of an
agent's text under `skills/` or `agents/`, or of `.claude-plugin/plugin.json`,
`.claude-plugin/marketplace.json` or `hooks/hooks.json` for topic 12) that harms that topic as its
sentence in `flow.topics` says, and the test fails on that change. When the reader cannot name such
a change, the test goes. The suite's tests name the rows of the merged list of 2026-12-08 that they
hold (`C084`, `X079`); `.claude/reviews/2026-12-08/minimal-suite/merged-list.md` in the main
checkout maps each row to its topics, and a test is read against its row's topics first.

The record is one folder in git beside this plan, `docs/plans/2026-12-12-suite-tests-read-by-the-lens/`:

- `inventory.tsv`: the 191 functions that `887ac9dae` added, as
  `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/inventory.py list` writes an id
  (`PATH::NAME` or `PATH::CLASS::NAME`): the lines of its list of `887ac9dae` that its list of
  `887ac9dae^` does not hold. A function that the suite renamed is a new name, and the list reads it.
  The difference is a set difference in Python: 700 ids at `887ac9dae^`, 826 at `887ac9dae`, 635
  in both, 191 added and 65 removed (the plan talk, question 2). Criterion 1, its case and the
  `Size:` line say 194: that count came from `comm` over the two lists, which `inventory.py`
  sorts in Python's order and `comm` reads in the locale's, so three ids in both lists counted as
  new (`tests/unit/guides/test_rulings_held.py::test_release_last_tag_and_another_persons_review_left_the_core_for_the_add_on_list`,
  `tests/unit/guides/test_rulings_held.py::test_the_command_keeps_the_name_lem`,
  `tests/unit/landing/test_start_conflict.py::test_the_conflict_wake_waits_for_the_review_stop_even_before_a_hold`).
  The rule of criterion 1, one line for each test the suite added, holds for the 191; the record,
  `measures.md` and the pull request say 191, with this paragraph as why the criterion says 194.
  No script of the task uses `comm`.
- `before.tsv`: the list of `887ac9dae^`, 700 functions, the tests this task does not read.
- `record/AREA.tsv`: the lines of one plan task, the test, a tab, and its line, in the forms of
  `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/check_record.py`.
- `check_record.py`: fails when a line of `inventory.tsv` has no line or two in `record/`, when a
  line has no form of the chart, when a `the same break as TEST` names a test that is neither kept
  in the record nor a test of `before.tsv` still on the branch, when a kept test is not in the
  branch's `tests/`, or when a removed one still is. It reads only the ids of `inventory.tsv` on the
  branch: a test that a later merge adds to `main` is no concern of the read. Beside the lens's
  forms it takes two (the ladder's gate on the plan talk's questions 4 and 7):
  `removed: red on the clean branch, CAUSE`; and, in the place of the lens's one-id `SAME_BREAK`,
  `removed: the same break as TEST (BREAK)`, with one `; TEST (BREAK)` more for each further break
  of the case, each TEST checked as the lens's form checks its one id. A third,
  `removed: by main in COMMIT, WHAT`, is the line of a test that a merge of `main` the branch was
  rebased onto took out or wrote again under another name.
- `shared.tsv`: each module under `tests/` that the suite added or changed and that a test of
  `inventory.tsv` imports, made by `shared.py` beside it from the two copies of `tests/`: its
  columns are `module`, `change` (added or changed), `names` (what the suite's tests import),
  `by the suite` and `by others` (the modules that hold a test of `before.tsv` and import it). It
  reads imports only: a data file read by its path (`tests/unit/store/records/before-*.json`) or
  a `conftest.py` fixture is not in it.
- `measures.md`: the counts of criterion 11, base and branch.
- `breaks.md`: each deliberate break of criterion 6, and the parts of criterion 7.

### One function, a table of cases

Some suite functions run a table: `tests/unit/store/test_store.py::test_store`, `test_cli`,
`test_sessions`, `test_moves` take one parametrized row for each rule of the merged list. The
record has one line for the function. Its reader reads each row of its table by the same chart:
a row that guards no topic, or that catches the same break as a kept test, leaves the table, and
the file's line under `## The bar` names each row that left. A function whose rows all go is
removed. A kept function's line names the topics of its kept rows.

## Tasks

Who does each task: task 1 is a code task for one builder, "tests after", since its scripts are
code and the read of tasks 2 to 5 is their run. Tasks 2 to 5 are the tester's run 2, one run of one
agent, in that order, by the ruling "On the standard track a tester, `lem-tester`, writes the
tests, and a builder writes code only": rule 7 of the tester's rules makes each removal its act,
with its reason under `## The bar`. The tester changes no file of the application: each deliberate
break of task 5 is reverted before any commit. Each criterion's line in this plan is
`- no test: REASON`, with the file or check that holds it.

1. **The inventory, the check, the base's counts and the backlog item.** Criteria 1 (the record's
   form), 10 and 11 (the base half). Tests after: its criteria are held by the record, the counts
   and the removed item. Files: `inventory.tsv`, `before.tsv`, `check_record.py`, `shared.tsv`,
   `measures.md` of the record's folder, and the removal of
   `docs/backlog/the-tests-of-the-new-suite-read-by-the-lens-of-a-break-worth-catching.md`.
   - `inventory.tsv` and `before.tsv` come from `inventory.py list` of the lens's folder, run on a
     copy of `tests/` of each commit (`git archive COMMIT tests`), never on the worktree.
   - `check_record.py` takes the form check of the lens's script and the changes the "record"
     list above names; it passes the gates (ruff and pyrefly hold every Python file of the
     checkout). With no record yet, it names the 191 missing lines and exits 1.
   - `measures.md`, base half, at `887ac9dae`: the count of `def test_*` (826), and each level's
     collected count, `env -u PYTEST_ADDOPTS .venv/bin/python -I -B -m pytest --collect-only -q -p no:cacheprovider` on that level's
     folders as `tests/levels.py` names them, through `lem fence --`.
2. **The read of `tests/unit/landing/`, `tests/unit/criteria/` and `tests/unit/asks/`** (69
   functions). Criteria 1 to 5 and 8. The tester's run 2. Files: those folders,
   `record/unit-landing-criteria-asks.tsv`.
3. **The read of the other folders of `tests/unit/`**: `settings/`, `task/`, `board/`, `cli/`,
   `store/`, `sessions/`, `addons/`, `guides/` (71 functions). Criteria 1 to 5 and 8. The tester's
   run 2. Files: those folders, `record/unit-other.tsv`.
4. **The read of the levels `contract`, `hooks`, `journeys`, `browser`, `release` and `model`**
   (51 functions). Criteria 1 to 5 and 8. The tester's run 2. Files: those folders,
   `record/levels.tsv`. Before any other line of its browser files, it picks the survivor of each
   main screen, as decision 3 says.
   - `tests/release/test_package.py` (C167) is red on the clean branch by inspection: its
     `COMMANDS` names `lem.__main__:main` and `lem.hooks.main:main`, and `[project.scripts]` of
     `pyproject.toml` names `lem.launch:lem` and `lem.launch:hook` (the plan talk, question 4).
     The tester runs it alone first (`lem fence -- '.venv/bin/python -I -B -m pytest -q
     tests/release/test_package.py'`). When it is red for that reason, the tester sets `COMMANDS`
     to the two lines of `[project.scripts]` in a commit of its own, a cheap defect of the suite
     by the bar of rule 6, runs it green, and only then reads it by the chart; its record line
     names that commit. A red for another reason takes the rule "A case red on the clean branch"
     of "What each read task holds to".
5. **The shared helpers, the deliberate breaks and the branch's counts.** Criteria 1, 6, 7, 9 and
   11. The tester's run 2. Files: the helper modules that `shared.tsv` names, `tests/fakes/**`,
   `tests/fixtures/**`, a test of `887ac9dae` put back by criterion 7, `breaks.md`, `measures.md`.
   - A helper that the suite added and that no kept test imports goes; a module that a test of
     `before.tsv` imports, or that `tests/__main__.py` or `tests/levels.py` imports, stays.
   - The parts to break come from the read before it, not from the kept set (the plan talk,
     question 5): each part of a topic in the lens task's
     `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/breaks.md`, in its two tables and
     its list of parts not guarded (topic 1 has four parts: a failed check, a must-fix, a changed
     criterion, a lowered bar), each part that a line of this task's record names, kept or
     `removed: the same break as TEST`, and the two-release rule. So a part whose last suite case
     went, and a part the lens found not guarded that a suite case may now guard (a write over
     another that came first, `src/lem/store/tasks.py::update`), each get a break.
   - The breaks: one for each of those parts, each a change of one place of the places "How it
     works" admits, under `src/`, an agent's text under `skills/` or `agents/`, or a file of the
     plugin under `.claude-plugin/` or `hooks/` (topic 4's skill that takes another command's
     name is `name: panel` in `skills/lem-panel/SKILL.md`, as the lens task's `breaks.md` made it,
     which `tests/unit/guides/test_plugin_shape.py::test_each_skill_and_agent_carries_lems_name_and_the_plugin_brings_nothing_else`
     reads; the plan talk, question 8), that harms that part, every test that remains on the branch run
     on it, the test that failed and the last line of its run written down, and the change
     reverted with `git checkout -- FILE`, after which `git diff --quiet HEAD -- src skills agents
     .claude-plugin hooks` is clean. Criterion 6's case is one of them. The run is the lens task's line, the five fast
     levels whole (`lem fence -- 'env -u PYTEST_ADDOPTS .venv/bin/python -I -B -m pytest -q -p
     no:cacheprovider -rfE --no-header tests/unit tests/model tests/histories tests/contract
     tests/hooks'`), with the files of `tests/release` or of a kept journey added when the break
     reaches them: the tests from before the suite run too, so a part an older test still catches
     brings no suite case back against criterion 5 (the plan talk, question 6).
   - A part that no kept test fails on: the same break runs on the suite's tests at `887ac9dae` in
     a probe of that commit (`lem probe add`), clean first and then with the break. Only a test
     that passes clean and fails with the break counts; it comes back, its line becomes `kept`,
     and the break runs again on the branch. A probe node that is a row of a table function comes
     back as that row, in its function on the branch, which may still be there. No such test: `breaks.md` names the part as not
     guarded, with that run as its proof; a part the suite never guarded is so listed as
     unprotected (criterion 7).
   - Last, each level's folder collects with no error (`--collect-only` through `lem fence --`),
     journeys and browser too, `check_record.py` passes, and the branch half of `measures.md` is
     written by the method of task 1.

What the criteria ask the pull request to give (criteria 1, 6, 7 and 11) reaches the pull request
on GitHub in two ways, since the body that `lem land propose` sends there is the short frame of
`src/lem/app/landing/pr_text.py::framed`: of the build's notes it takes only the lines of `##
Decisions` (`pr_folds.parted`, `pr_text.decided`), and the part `## The tests` goes only into the
details file in the task directory, which the merge agent reads (`pr_standard.blocks`,
`propose.act`, which sends `texts[0]` alone) (the plan talk, question 3).

- The record's folder is committed on the branch, so the pull request's files hold it: `record/`
  with the line of each test (criterion 1), `breaks.md` with each break's topic and part, its file
  and line, the test that failed and the last line of its run, and each part named as not guarded
  (criteria 6 and 7), and `measures.md` with the counts of base and branch and each command that
  gave them (criterion 11).
- The lead's notes for `propose` carry, under `## Decisions`, the line of decision 2 with the
  record folder's path, the totals of the record (kept for each reason, and removed), and the
  names of `breaks.md` and `measures.md`: that line is in the body on GitHub, which so links the
  record. The lead's `report.md` keeps the same under "the tests", which the landing copies into
  `## The tests` of the details for the merge agent.

## What each read task holds to

- A test that `docs/rulings/history.md` names stays, and a guard named as a whole file keeps the
  whole file. A guard never goes as a duplicate.
- A test that reads a record of the release before stays, whatever it asserts.
- Each level keeps at least one case.
- A case is read by a break only when it passes on the clean branch: a failure on clean code
  proves no break. A case red on the clean branch takes the owner's ruling "A check of Lem's
  repository that fails is never run again in order to pass: its cause is found and fixed, or the
  case is deleted with the reason written where it was" (`docs/rulings/rulings.md`, "The plan, the
  build and the tests"; the ladder's gate on the plan talk's question 4):
  1. A red that names a fault of the machine (a tool missing, such as `uv` for
     `tests/release/test_package.py::built`) is put right on the machine, and the case runs again;
     that run is no rerun by the ruling's own limit.
  2. A red that stays is a defect of the suite: its cause is found and fixed in a commit of its own
     (task 4's C167 line is one), and the case is then read by the chart like any other.
  3. A cause the tester does not fix: the case is deleted, with the reason as a comment at its
     place and in the commit that deletes it, and its record line is `removed: red on the clean
     branch, CAUSE`, a form that task 1's `check_record.py` takes. No case stays kept while red.
- A helper inside the task's folders goes when no kept test and no test of `before.tsv` uses it. A
  module that `shared.tsv` names is task 5's.
- A comment under `src/` that names a removed test goes into the tester's report with its file and
  line, for the polish pass; nothing under `src/` changes in its run.
- The tester's report gives one line for each file it cut, `- PATH: REASON`, the reason in a few
  words with the record's file named, and commits those lines under `## The bar` with the removal.
- It runs the remaining tests of its folders through `lem fence --`, and ruff and pyrefly on its
  paths.

## Decisions of the plan

1. **A suite test that catches the same break as a test from before the suite goes, and the older
   test stays.** The ask reads only the suite's tests, and `task.md` puts the tests of `main` before
   the suite out of scope, since the lens task read them. The rule that came with the lens, "a new
   test only for a break that no test on the base catches", points the same way: the suite's test is
   the new one. Undo: read the older test by the lens in a task of its own, and keep the suite's.
2. **The record is in git beside this plan**, as the lens task's record is, so that the pull
   request links it and it stays after the worktree goes. Undo: remove the folder; `## The bar`
   keeps one line for each file.
3. **The browser screens are counted over the kept set of both groups.** The tests of `before.tsv`
   under `tests/browser/` stay as they are. Task 4 first writes, for each of the ten main screens of
   `AGENTS.md`, which kept browser cases reach it, those of `before.tsv` and those of the suite. A
   screen that no case of `before.tsv` reaches keeps one suite case, the one that reaches the most
   such screens, with the line `kept: main screen NAME`. Every other suite browser case is read by
   the lens. Undo: keep each suite browser case as the one case of its screen, and read the older
   browser cases in a task of their own.
4. **A table's row is read like a test** (the part "One function, a table of cases" above). The
   merged list gave one row for each rule, and a whole function kept for one row would keep rows
   that guard nothing. Undo: put each removed row back from `887ac9dae`.
5. **The counts of criterion 11 are the functions and the collected cases, with no times.** The
   ask asks for no time; a timed run of every level costs two runs of the whole suite on the
   owner's machine for a number the read does not use. Undo: time each level with the method of
   the lens task's `measures.md`.
6. **The tester makes the deliberate breaks of task 5**, where criterion 6's case says "a
   builder", as the lens task did: the tester starts as a builder does and keeps the builder's
   standing rules, and each break is reverted before any commit, so no commit of the tester changes
   a file under `src/`, `skills/`, `agents/` or the plugin's. Undo: a builder takes task 5's breaks
   after the tester's run 2.

## What it will not verify

- That each removed test guards nothing: the breaks check the kept tests, one break for each part
  of a topic, and not every defect a removed test could have caught.
- The tests on `main` before the suite: the lens task read them, and this task reads none of them.
- Two suite tests of two areas that catch the same break: the tester reads one area at a time.
- The time of each level, by decision 5.

## Plan talk

Who argued the plan: the reviewer, Codex, GPT 6.3 Astra at high effort as its pane's status line
showed (the seat `codex/gpt-6.3-astra:high` of `.lem/settings.toml`), sat alone, with no stand-in;
the defender, Claude Code, Opus 5.5 at high effort as its pane's status line showed. Two model
families. Six turns, with the turns in `talk-turns.md` of the task directory. Both paragraphs of
the reviewer's say-back agreed with the criteria and the worktree's code, so there is no question 1.

The list, as the reviewer gave it:

2. **Which ids make the inventory?** The suite added 191 functions, not 194: a set difference of
   the two lists gives 635 in both and 65 removed; 194 came from `comm`, which reads the
   Python-sorted lists in the locale's order. Repaired in 2e583ef61 (the counts, the three ids,
   and why criterion 1 still says 194 with its rule kept). Closed at the cause. Settled, with the
   cite of the reviewer's run of `inventory.py::tests_of` on both archives; settled by the two,
   not checked by the review.
3. **How does the evidence reach the pull request on GitHub?** `pr_text.framed` takes only `##
   Decisions` of the notes, `## The tests` goes only to the details file, and `propose.act` sends
   `texts[0]` alone. Repaired in 13b08f00d: the record folder is in the pull request's files, and
   a notes line under `## Decisions` gives the folder and the totals. It held once (a recorded
   decision is not copied there, `skills/lem/stages/land.md` step 6; a plain path is no link);
   the refutation: the folder's path and the totals are not in the decision record, which land.md
   line 318 admits, and `pr_notes.no_media` keeps a Markdown link that is not into `media/`.
   Closed at the cause, with the reviewer's note that criterion 1 needs that line to be a
   Markdown link, since a plain path stays plain text on GitHub. Settled by the two, not checked
   by the review.
4. **What happens to a suite case red on the clean branch?** `tests/release/test_package.py`
   (C167) asserts `lem.__main__:main` where `[project.scripts]` names `lem.launch:lem`. Repaired
   in 9b7963398 (fix `COMMANDS` by rule 6, else file and keep the case as `kept: red on the clean
   branch, ITEM`). It held, and no refutation: that line is no form of the chart that task 1's
   check takes from the lens's `check_record.py`, it names no protection as criterion 1 asks, and
   "a red for another reason" would file a machine fault (no `uv`) as a defect of the suite, which
   "A release" in `AGENTS.md` keeps apart. A design choice: the plan's repaired rule against a line
   within the chart's forms with its protection and a machine fault put right on the machine.
   The ladder's gate decided it by the owner's ruling "A check of Lem's repository that fails is
   never run again in order to pass: its cause is found and fixed, or the case is deleted with the
   reason written where it was" (decision 9, `--by gate`): a fault of the machine is put right and
   the case runs again, a cause is fixed, else the case is deleted with its reason and the line
   `removed: red on the clean branch, CAUSE` (70fe7ed2a).
5. **How does task 5 find a part whose last suite case went, or one the suite never caught?**
   Repaired in 3ea67d1a2: the parts to break are those of the lens task's `breaks.md`, those the
   record names, and the two-release rule. It held (an older test that fails skips the probe, so
   a part the new suite never caught is not told apart); the refutation (criterion 7 lists only an
   unprotected part, and an older test protects it) did not close it. A design choice: whether
   criterion 7's list reports the parts the new suite never caught, or only the parts no test on
   the branch catches; in either case the older test guards the branch. No level of the ladder
   settled it (decision 11, `--by lead --unsettled`, which makes the pull request not green): the
   gate held it, the personas split (developer A, teammate C), the dialectic confirmed one break of
   A (criterion 7's second clause read alone) against the fact that the rewrite kept the lead's
   rule "a part that no test of `887ac9dae` catches", and the experts split (Fable A, GPT 6.3 Astra
   B). The plan stands as it is: the list names only the parts no remaining test catches, and a
   part an older test alone catches is in the table of breaks with that test. The first brief of
   the experts lacked the rewrite's fact; its one answer (Astra, B) was not recorded, and both
   experts answered a second brief that holds both facts.
6. **Which tests decide whether a case comes back?** Repaired in 607918228: each break runs every
   test that remains, the older ones too (the lens task's fast-level line), and a probe row comes
   back as a row. Closed at the cause. Settled by the two, not checked by the review.
7. **How does the chart tell a partial overlap from a duplicate?** Repaired in 8452d02a3: question
   G reads each break the reader can name for the case, and the C077 lock row stays. It held, and
   no refutation: a line that names each break with its catcher fails `SAME_BREAK` of the lens's
   `check_record.py`, one id with no words, which task 1 takes. A design choice: the repaired rule
   against a record form that carries it. The ladder's gate settled it as checkable (decision 10,
   `--by gate`): criterion 5 excludes reading the first break alone, and `check_record.py`'s
   `SAME_BREAK.fullmatch` excludes the line without a new form; task 1's check takes
   `removed: the same break as TEST (BREAK); TEST (BREAK)` (70fe7ed2a).
8. **Which break serves topic 4's skill name?** Repaired in 7a832f985: a break may change one
   place under `src/`, `skills/`, `agents/`, `.claude-plugin/` or `hooks/`, reverted and checked
   clean. Closed at the cause. Settled by the two, not checked by the review.
9. **How does the release case of C087 stay?** Repaired in 159e1425c: another test counts for
   question G only when it runs where the case runs, so a release case is a duplicate only of
   another release case. Closed at the cause. Settled by the two, not checked by the review.

Each mechanism a repair added sits on a decision of the plan, and the reviewer called each at the
cause, none a layer: the run of every remaining test on a break (question 6) and the rule that a
case is read by a break only when it passes clean (question 4) change the plan's task 5 and its
rules, not a layer over them. Raised after the first turn: none. Refused as unpriced: none.
Decisions named by two questions: task 1's record forms (questions 4 and 7), task 5's breaks
(questions 5 and 6), and the chart's question G (questions 7 and 9).

What changed in the plan, by question and task: question 2, "How it works" and tasks 1 to 3 (the
counts); question 3, the paragraph after task 5; question 4, task 4 and "What each read task holds
to"; questions 5, 6 and 8, task 5; questions 7 and 9, "How it works" (question G of the chart).

## The bar

Each line names a file the read cut and why; each removed test's verdict is its line in the
record file named.

- tests/unit/asks/test_inbox_wakes.py: row C175-status (no topic: with `why in {"inbox", "status"}` for `why == "inbox"` in `src/lem/app/sessions/waking.py` `stays`, only this row fails, and a status wake with no live session opens none, the read of 12bdf8ec9, should 4) (record/unit-landing-criteria-asks.tsv)
- tests/unit/asks/test_questions.py: row C170-inbox of test_questions (the same break as `tests/unit/addons/outside/test_away_move.py::test_ten_minutes_with_no_input_move_the_page_s_questions_and_close_the_page`); row X033-typed-withdraws of test_questions (the same break as `tests/unit/asks/test_answer_ends_the_page.py::test_criterion_5_his_typed_answer_withdraws_its_question_and_ends_the_page_last`) (record/unit-landing-criteria-asks.tsv)
- tests/unit/criteria/test_approve.py: row C093-page-yes-to-changed-bytes of test_criteria_approve (the same break as `tests/unit/asks/test_criteria_review_answer.py::test_criterion_2_his_answer_is_bound_to_the_bytes_of_criteria_md_the_page_showed`) (record/unit-landing-criteria-asks.tsv)
- tests/unit/criteria/test_contract.py: row spaces-and-a-test-line-keep-it of test_the_contract_mark (no topic); row the-fast-track-reads-back of test_the_criteria_reader (the same break as `tests/unit/criteria/test_show.py::test_the_fast_tracks_criterion_needs_its_approval_and_is_recorded`) (record/unit-landing-criteria-asks.tsv)
- tests/unit/criteria/test_decisions.py: row C104-his-help-ends-hold-and-wait of test_breaker (the same break as `tests/unit/owner/test_owner_word_decisions_proof.py::test_criterion_7_his_typed_words_after_the_stop_end_it_and_stay_with_the_decision`); row C104-proposal-after-his-help of test_breaker (no topic); row C106-one-vote of test_ladder (the same break as `tests/unit/criteria/test_persona_votes.py::test_one_persona_in_one_family_typed_three_ways_is_one_vote`); row C107-experts-agree of test_ladder (the same break as a kept row of test_ladder) (record/unit-landing-criteria-asks.tsv)
- tests/unit/landing/green/test_checks.py: row c018-same-inputs-and-digest of test_a_kept_run_is_taken_only_on_the_live_inputs_and_criteria, row c023-other-spaces-only of test_a_plan_whose_criteria_are_not_the_approved_ones_is_refused, row c023-the-approved of test_a_plan_whose_criteria_are_not_the_approved_ones_is_refused, row c009-moved-base-no-strict-rule of test_checks_hold, row c009-same-tip-and-inputs of test_checks_hold (no topic); row c023-added of test_a_plan_whose_criteria_are_not_the_approved_ones_is_refused (the same break as `tests/unit/criteria/test_show.py::test_a_plan_cannot_add_an_unrecorded_criterion`); row c023-other-size of test_a_plan_whose_criteria_are_not_the_approved_ones_is_refused, row c023-reworded of test_a_plan_whose_criteria_are_not_the_approved_ones_is_refused (the same break as `tests/unit/criteria/test_show.py::test_the_plans_criteria_against_the_approved_ones`); row c023-the-recorded-change of test_a_plan_whose_criteria_are_not_the_approved_ones_is_refused (no topic: with `if said or changes.changes` in `src/lem/model/criteria/plan.py` `against`, which refuses every plan after a recorded change, only this row fails, and the task gets a refusal, review 3, should 2); row c018-criteria-the-same of test_a_run_whose_criteria_changed_while_it_ran_is_not_written (the same break as `tests/unit/landing/test_later_run_read.py::test_the_record_keeps_the_newest_failed_run_past_a_later_one_that_holds`); row c018-digest-changed of test_a_run_whose_criteria_changed_while_it_ran_is_not_written (the same break as `test_criteria_changed_while_the_checks_ran_refuse_an_earlier_proof_they_could_take`); row c018-criteria-changed-since-the-run of test_checks_hold (the same break as `tests/unit/landing/green/test_review.py::test_a_criterion_is_proved_only_by_a_red_base_and_a_green_tip`) (record/unit-landing-criteria-asks.tsv)
- tests/unit/landing/green/test_proof.py: row c016-cannot-start-on-the-base-127 of test_proof, row c016-passes-on-the-base of test_proof (the same break as `tests/unit/landing/test_base_broke_proof.py::test_a_failed_proof_keeps_the_check_s_own_refusal`); row c016-red-on-base-green-on-branch of test_proof (no topic: a control, the proof that is allowed); row c019-a-verdict-that-it-shows-nothing of test_proof_verdict (the same break as `tests/unit/landing/test_later_run_read.py::test_the_short_read_that_says_a_test_was_skipped_is_not_green_and_names_it`); row c019-one-command-under-two-criteria-two-verdicts of test_proof_verdict, row c019-one-verdict-for-each-test of test_proof_verdict (the same break as a kept row of test_proof_verdict); row c019-the-same-line-two-times-one-verdict of test_proof_verdict, row c020-no-proof-and-no-verdict of test_proof_verdict, row c021-other-words-of-the-output of test_proof_verdict (no topic); row c020-a-silent-attempt-gives-none of test_proof_verdict (no topic: with the early return for a silent attempt gone from `src/lem/model/landing/green_proof.py` `refused`, only this row fails, and Lem refuses to record a silent review, a refusal, the read of 12bdf8ec9, should 3) (record/unit-landing-criteria-asks.tsv)
- tests/unit/landing/green/test_review.py: row c015-red-on-base-green-on-tip of test_a_criterion_is_proved_only_by_a_red_base_and_a_green_tip (the same break as `tests/unit/landing/test_short_body.py::test_criterion_1_a_test_reads_as_proved_only_when_the_review_took_its_proof`); row c013-no-reason of test_a_proposal_is_green_exactly_when_it_has_no_reason_key, row c013-one-reason-with-words of test_a_proposal_is_green_exactly_when_it_has_no_reason_key (the same break as `tests/model/test_green.py::test_a_proposal_is_green_exactly_when_green_gives_no_reason`); row c007-clean-merge-is-the-tree of test_a_review_covers_a_new_tip_only_by_a_carry_git_showed, row c007-merge-is-another-tree of test_a_review_covers_a_new_tip_only_by_a_carry_git_showed (the same break as `tests/unit/landing/test_carry.py::test_a_rebase_is_shown_only_by_a_clean_merge_with_the_tips_tree`); row c007-merge-clashes of test_a_review_covers_a_new_tip_only_by_a_carry_git_showed (no topic: with `after.differ` for `rebased.unshown(merged, after.differ)` in `src/lem/model/landing/base.py` `judged` only this row fails, and the task gets the refusal "nothing to land" in place of the refusal of a lost change, a refusal either way, review 2, should 3); row c007-new-tip-no-rebase of test_a_review_covers_a_new_tip_only_by_a_carry_git_showed (the same break as a kept row of test_a_review_covers_a_new_tip_only_by_a_carry_git_showed); row c007-newer-review-of-another-tip of test_a_review_covers_a_new_tip_only_by_a_carry_git_showed (the same break as `tests/unit/landing/test_carry.py::test_base_records_the_review_it_proved_in_the_same_second`); row c007-same-tip-no-rebase of test_a_review_covers_a_new_tip_only_by_a_carry_git_showed (no topic); row c007-silent-and-resolution-reads-after-it of test_a_review_covers_a_new_tip_only_by_a_carry_git_showed (the same break as `tests/unit/landing/test_carry.py::test_a_clean_conflict_can_carry_owner_approval_without_a_merge_agent_verdict`); row c005-empty-list of test_a_review_form_with_no_bar_list_or_too_few_must_fix_is_refused (the same break as `tests/unit/landing/test_review.py::test_a_bar_not_held_makes_the_read_after_a_conflict_whole_and_its_list_decides`); row c005-held-with-its-reason of test_a_review_form_with_no_bar_list_or_too_few_must_fix_is_refused, row c005-one-must-fix-for-one-not-held of test_a_review_form_with_no_bar_list_or_too_few_must_fix_is_refused (the same break as `tests/unit/landing/test_review.py::test_the_review_s_list_of_lowered_bars_is_decoded_and_kept`); row c005-silent-no-list of test_a_review_form_with_no_bar_list_or_too_few_must_fix_is_refused (no topic: a control, the form that is allowed); row c008-no-edit-one-read of test_an_edit_of_the_settings_gets_the_full_set_at_the_least (the same break as `tests/unit/landing/test_review.py::test_a_resolution_of_a_conflict_gets_one_read_of_what_it_changed`); row c008-settings-edit-one-read of test_an_edit_of_the_settings_gets_the_full_set_at_the_least (the same break as `tests/unit/landing/test_review.py::test_the_floor_is_full_when_careful_a_round_for_a_large_plan_or_after_a_must_fix`); row c014-fast-green of test_the_pull_request_s_text_says_what_its_record_says, row c014-standard-green of test_the_pull_request_s_text_says_what_its_record_says (no topic: controls, the text of a green pull request) (record/unit-landing-criteria-asks.tsv)
- tests/unit/landing/test_forge_merge_answers.py: row merged of test_forge_merge_answers_each_answer_has_its_result (the same break as `tests/contract/test_forge_gh.py::test_a_merge_passes_the_proposed_head_as_the_head_github_must_match`) (record/unit-landing-criteria-asks.tsv)
- tests/unit/landing/test_git_acts.py: row no-push of test_a_proposal_adopts_only_the_pull_request_at_lems_recorded_push (the same break as `tests/unit/landing/test_stop_merge.py::test_a_pull_request_somebody_else_opened_on_the_branch_is_refused_before_any_write`); row recorded-push of test_a_proposal_adopts_only_the_pull_request_at_lems_recorded_push (the same break as `tests/histories/test_cutoffs.py::test_a_proposal_cut_off_after_its_push_and_request_adopts_both_and_pushes_nothing_again`); test_invariants_refuse_the_protected_branches_and_the_base_outside_its_merge, all its rows, row main-checkout of test_the_base_follows_in_the_checkout_on_the_base_only (no topic); test_invariants_refuse_the_protected_branches_and_the_base_outside_its_merge, all its rows (the same break as `tests/unit/landing/test_start.py::test_a_protected_task_branch_or_the_base_starts_no_landing`); test_invariants_refuse_the_protected_branches_and_the_base_outside_its_merge, all its rows (the same break as `tests/model/test_clean.py::test_nothing_goes_from_a_protected_branch_or_a_worktree_with_changes`); test_invariants_refuse_the_protected_branches_and_the_base_outside_its_merge, all its rows (the same break as `tests/unit/landing/test_merge_evidence.py::test_merge_evidence_the_merge_agent_merges_nothing_into_a_protected_base`); test_invariants_refuse_the_protected_branches_and_the_base_outside_its_merge, all its rows (the same break as `test_a_proposal_from_a_protected_branch_or_the_base_pushes_and_writes_nothing`); row linked-worktree of test_the_base_follows_in_the_checkout_on_the_base_only (no topic: a control, the checkout that follows); row dropped-with-commits of test_the_cleanup_keeps_what_holds_work_of_its_own (the same break as `tests/model/test_clean.py::test_a_branch_goes_only_when_its_commits_are_landed_or_held_by_a_base`) (record/unit-landing-criteria-asks.tsv)
- tests/unit/landing/test_merge_approval.py: test_approval_an_approved_task_on_a_moved_base_waits_for_checks_on_it, the same break as `tests/histories/test_owner_merge.py`; rows the recheck runs (no topic), the approved reasons and a subset of them (the same break as `test_stop_list.py`), a new must-fix key (the same break as `tests/model/test_approval.py`) and Lem's own refusal for a moved base (the same break as `tests/histories/test_owner_merge.py`) (record/unit-landing-criteria-asks.tsv)
- tests/unit/landing/test_merge_authority.py: row criteria moved of test_merge_authority_each_reason_refuses_the_merge_agent_in_its_own_words (the same break as `tests/model/test_merge.py::test_approval_of_changed_criteria_refuses_an_otherwise_valid_agent_merge`); row his review word of test_merge_authority_each_reason_refuses_the_merge_agent_in_its_own_words (the same break as `tests/model/test_approval.py::test_with_his_word_that_he_reviews_it_no_reader_gives_the_merge_to_the_agent`); row land owner in his own file of test_merge_authority_each_reason_refuses_the_merge_agent_in_its_own_words (the same break as `test_his_local_file_refuses_the_merge_agents_merge_and_no_call_reaches_the_forge`); row land owner in the team's file of test_merge_authority_each_reason_refuses_the_merge_agent_in_its_own_words (the same break as `test_the_teams_file_refuses_the_merge_agents_merge_and_no_call_reaches_the_forge`); row not green of test_merge_authority_each_reason_refuses_the_merge_agent_in_its_own_words (the same break as `tests/model/test_green.py::test_the_merge_reads_again_green_s_own_reasons_and_the_proposal_s_fast_lines`); test_merge_authority_with_no_reason_the_merge_agent_merges, test_with_his_own_files_unread_the_same_merge_reaches_the_forge (no topic) (record/unit-landing-criteria-asks.tsv)
- tests/unit/landing/test_merge_calls.py: test_merge_calls_the_servers_standing_merge_does_not_try_a_tip_github_refused, the same break as `tests/histories/test_merge_calls.py` and `test_merge_approval.py`'s GitHub refusal; row his word for the call's moment and commit (no topic: the call that is allowed) (record/unit-landing-criteria-asks.tsv)
- tests/unit/landing/test_merge_evidence.py: row another head of test_merge_evidence_his_word_is_refused_on_evidence_that_does_not_hold (the same break as `tests/model/test_merge.py::test_a_merge_goes_only_through_the_open_request_at_the_proposed_tip_lem_pushed`); test_merge_evidence_his_word_merges_when_the_evidence_holds (the same break as `tests/unit/landing/test_owner_word_proof.py::test_criterion_2_a_whole_sentence_he_typed_after_the_proposal_merges_and_shows`) (record/unit-landing-criteria-asks.tsv)
- tests/unit/landing/test_merge_line.py: row with no front of test_merge_line_an_approval_behind_the_front_starts_no_run (the same break as `tests/histories/test_owner_merge.py::test_his_word_refused_for_the_base_stands_and_the_server_requires_new_checks`); row his own word behind the front of test_merge_line_every_other_merge_waits_for_the_front (no topic: with `front_refusal` called only when `not word(asked) or landing.standing is not None` in `src/lem/model/landing/merge.py` only this row fails, and his first word on a task merges it before the task at the front, his own merge of a task whose evidence is still read, after which the front's run needs the moved base again, review 3, should 1); row the recheck runs of test_merge_line_the_task_at_the_front (the same break as `tests/unit/landing/test_front_wait.py::test_his_merge_meets_the_fronts_refusal_and_never_not_due`); row the merge agent's merge with no front of test_merge_line_every_other_merge_waits_for_the_front (the same break as `tests/unit/landing/test_merge_calls.py::test_merge_intent_a_call_with_no_answer_is_called_again_only_on_his_word_for_it`); row a red recheck gives the front up of test_merge_line_the_task_at_the_front (the same break as `tests/unit/landing/test_merge_approval.py::test_approval_a_red_recheck_leaves_the_merge_line`) (record/unit-landing-criteria-asks.tsv)
- tests/unit/landing/test_merge_lock.py: test_merge_lock_a_holder_whose_process_died_reads_as_none, no topic (record/unit-landing-criteria-asks.tsv)
- tests/unit/landing/test_tool_answers.py: rows tracker, agtermctl and plannotator, absent and asleep, no topic: an empty answer of the issue tracker, of agterm or of the Inbox merges, pushes and approves nothing (record/unit-landing-criteria-asks.tsv)
- tests/unit/landing/verdict_reads.py: the module, a helper with no test: on the base only `export_notes.py`'s `called` and `old_call` imported it, and no kept test calls them; `as_lem_0_4_25` and `OldMergeRead` no test used on the base already
- tests/unit/addons/flow/test_corrections.py: test_a_request_of_32000_bytes_goes_to_jev_and_one_byte_more_is_queued_unjudged, all its rows, test_a_time_out_of_jev_is_one_line_of_the_log_and_queues_nothing (no topic) (record/unit-other.tsv)
- tests/unit/board/duties/test_merge_duty.py: row a conflict at the proposed tip of test_merge_duty_names_whom_the_server_merges_for, row a merge call on record of test_merge_duty_names_whom_the_server_merges_for, row his park of test_merge_duty_names_whom_the_server_merges_for, row the server runs another task's merge of test_merge_duty_names_whom_the_server_merges_for (no topic); row his approval stands of test_merge_duty_names_whom_the_server_merges_for (no topic: a control; with the approval check of `merger_of` gone, a merge is only stopped); row his review word and no approval of his of test_merge_duty_names_whom_the_server_merges_for, row one of his reasons and no approval of his of test_merge_duty_names_whom_the_server_merges_for (the same break as `tests/model/test_approval.py::test_with_his_word_that_he_reviews_it_no_reader_gives_the_merge_to_the_agent`) (record/unit-other.tsv)
- tests/unit/board/duties/test_server_contract.py: rows C196, X086 x2, C197-cleans, C197-before-merge (the same break as `tests/histories/test_endings.py`) and C200 of test_duties, no topic, controls or the same break as a kept row (record/unit-other.tsv)
- tests/unit/board/service/test_read_contract.py: test_a_task_file_reaches_no_file_outside_the_task, all its rows (no topic); row host-own-asgi of test_door_lets_in_only_the_request_its_listener_reads, row host-own of test_door_lets_in_only_the_request_its_listener_reads (no topic: controls, the page that he gets; `host_refusal` made to refuse the own host fails the kept `tests/unit/board/service/test_explainer_route.py::test_criterion_4_one_current_page_the_others_in_a_closed_fold_and_a_click_opens_one`) (record/unit-other.tsv)
- tests/unit/board/test_server_start.py: row another-install-at-a-higher-release of test_replaces, row another-install-at-a-lower-release of test_replaces (the same break as `tests/unit/board/test_install_replaces.py::test_on_a_mac_with_a_switch_only_the_install_it_names_replaces_another`); row another-install-at-the-same-release of test_replaces, row the-same-install-with-the-same-code-and-settings of test_replaces (no topic) (record/unit-other.tsv)
- tests/unit/cli/test_agent_commands.py: the file, a check of the texts' words, no topic (record/unit-other.tsv)
- tests/unit/cli/test_commands.py: row C203-raised-fault of test_cli (the same break as a kept row of test_cli); row C203-raised-refusal of test_cli (the same break as `tests/unit/settings/test_init.py::test_init_refuses_a_settings_file_that_exists_and_changes_nothing`); row C204-version of test_cli, test_each_command_of_the_tree_answers_its_help, all its rows (no topic) (record/unit-other.tsv)
- tests/unit/store/test_locks.py: the file, the same break as `tests/unit/landing/test_places.py` (record/unit-other.tsv)
- tests/unit/store/test_release_before.py: row x022, the same break as `tests/unit/criteria/test_show.py`; row c087 stays by the two-release rule (record/unit-other.tsv)
- tests/unit/task/test_git_environment.py: four rows of the table; GIT_DIR-said, GIT_WORK_TREE-output, GIT_COMMON_DIR-said and GIT_INDEX_FILE-output hold each name and each path's break (record/unit-other.tsv)
- tests/browser/test_board_screens.py: test_the_index_lists_each_workspace_once_and_links_to_its_board and test_each_card_stands_in_its_column_and_a_write_moves_one_with_its_panel_open, with `written`, `live` and `MOVED`, no topic (`tests/browser/test_workspaces.py` reaches the index) (record/levels.tsv)
- tests/browser/test_panel_screens.py: test_the_overview_keeps_its_task_through_an_outage_and_catches_up_by_its_stream (no topic) (record/levels.tsv)
- tests/contract/test_git_acts.py: row origin-branch of test_a_delete_acts_only_at_the_commit_named_and_no_dirty_worktree_goes, the same break as `tests/contract/test_forge_gh.py`'s test_a_branch_copy_is_deleted_only_at_the_commit_named (record/levels.tsv)
- tests/contract/test_landing_git.py: row x014-an-item-only-commit of test_only_a_commit_of_the_filed_items_carries_the_checks (no topic: the carry that is allowed); row x014-an-item-that-was-there of test_only_a_commit_of_the_filed_items_carries_the_checks (the same break as `tests/unit/landing/test_review.py::test_an_edit_of_the_tasks_item_or_deletion_of_another_invalidates_coverage`) (record/levels.tsv)
- tests/contract/test_settings_source.py: test_a_read_of_the_bases_file_that_git_cannot_answer_is_refused, all its rows (no topic: no break of one place fails it, since each break of `settings/base_copy.py` `shown` and `adapters/git_cli_facts.py` `show` fails `tests/contract/test_team_settings_base.py` and not this case) (record/levels.tsv)
- tests/hooks/test_entry.py: test_a_selector_lem_has_not_says_nothing (no topic) (record/levels.tsv)
- tests/hooks/test_machine_yes.py: row collect-as-a-word of test_the_hook_and_the_app_say_yes_to_the_same_machine_files (the same break as `tests/unit/sessions/test_hook_rules.py::test_corrections_need_the_machines_yes_in_a_home_of_this_lem`) (record/levels.tsv)
- tests/hooks/test_versions.py: row one-version of test_the_line_names_the_half_behind_with_its_update (the same break as `tests/unit/settings/doctor/test_command.py::test_without_git_the_check_exits_1_with_its_rows_and_the_refusal_that_names_git`: `versions.behind` gives a line for one version, run after the rebase onto 9eae02268, `breaks.md`) (record/levels.tsv)
- tests/journeys/landing/test_checks.py: test_status_says_a_run_waits_for_a_place_while_the_one_landings_place_is_held, with `machine()`, no topic: a status line (record/levels.tsv)
- tests/journeys/test_plugin_load.py: the file, the same break as `tests/journeys/test_plugin_agents.py` and `tests/hooks/test_manifest.py` (record/levels.tsv)
- tests/journeys/test_skeleton.py: test_a_fast_track_task_lands_and_each_step_is_the_due_one, with `OWNER_NOTES` and `OWNER_WIP`, the same break as `tests/journeys/landing/test_fast_track.py` (record/levels.tsv)
