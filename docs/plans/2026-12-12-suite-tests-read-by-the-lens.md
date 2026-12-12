# The tests of the new suite read by the lens of a break worth catching

careful: yes, because the read removes tests and so reaches four of the owner's topics: "A pull request says green when it should not" (the bar goes lower when a test goes), "A change bends a ruling of the owner" (the suite's new guards of `docs/rulings/history.md`), "The landing lets through a change that should not land" (the landing level runs the cut suite) and "A criterion's test is taken as its proof when it is not" (the deliberate breaks are the proof that the kept tests still fail).

## Acceptance criteria

Size: full, because the read decides, for each of the 194 test functions that the new suite added to `main`, whether it stays, and proves the kept ones with deliberate breaks.

1. Each of the 194 tests that the new suite added gets one line in a list that the pull request links: kept, with what it protects (a listed risk area, the rule that an older release still reads new files, or one of the owner's recorded rules), or removed, with why.
   1. The suite's commit `887ac9dae` added 194 functions to `tests/`, by the AST count of `def test_*` against its parent.
   2. `tests/unit/store/test_release_pair.py::test_release_pair` reads three records that Lem 0.4.29 wrote.
   3. Its line says "kept: two-release rule".
2. A test that `docs/rulings/history.md` names as a ruling's guard stays, or is removed only in a commit that names its replacement on its line; `test_green_gives_the_keys_of_each_input` (the guard of the ruling on the lowered green bar) stays, and `tests/unit/guides/test_rulings.py` passes on the branch.
3. A suite test that reads a record of the release before stays, by the two-release rule, whatever else it asserts.
4. Each of the ten main screens of Lem's web board keeps at least one browser test; a new-suite test that is a screen's only browser test stays, and any extra browser test for a screen is judged by the same rule as every other test.
5. When a new-suite test catches only a break that another remaining test also catches, it is removed with the reason 'the same break as TEST', and at least one test that catches that break always stays.
   1. A suite test and a test that was on `main` before the suite fail on the same break.
   2. The test from before the suite stays, since this task does not read it.
   3. The suite test's line says "removed: the same break as" and names the other test.
6. For each risk area, and for the old-release rule, that a kept new test protects, the builder breaks the code on purpose at least once, sees a kept test fail, and undoes the break so that nothing under `src/` changes; the pull request lists each break as the area, the file and line, the failing test and the last line of its output.
   1. A builder makes the write of a task's record drop the key `went_on`.
   2. `tests/unit/store/test_release_pair.py::test_release_pair` fails.
   3. The builder reverts the line, and the pull request lists the break under the two-release rule.
7. If, after the cut, a deliberate break in an area that a new-suite test used to protect makes no remaining test fail, the removed test that catches it is restored before merge; an area that no test of the new suite ever caught is listed in the pull request as unprotected, and no new test is written for it.
8. Each removed test carries its reason under `## The bar` of this plan, one line for each file, so that the review reads why it went.
9. The full pre-merge check (`.venv/bin/python -I -B tests --level landing`) passes on the branch, linters included; a test helper module used only by removed tests is deleted with them, and one that a kept test imports stays.
10. The backlog item `docs/backlog/the-tests-of-the-new-suite-read-by-the-lens-of-a-break-worth-catching.md` leaves the backlog in the branch, since this task is its whole work.
11. The pull request gives, for the base and the branch, the count of `def test_*` functions under `tests/` and the count of collected cases of each level, each with the command that gave it.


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
its line names each break with the test that catches it. A case that alone catches one of its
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
  branch: a test that a later merge adds to `main` is no concern of the read.
- `shared.tsv`: each module under `tests/` that the suite added or changed and that a test of
  `inventory.tsv` imports, with the names it imports and the files outside the suite that import it
  too.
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
     collected count, `.venv/bin/python -I -B -m pytest --collect-only -q` on that level's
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
     names that commit. A red for another reason is filed as an item, and the case's line is
     `kept: red on the clean branch, ITEM`, read by no break.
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
  proves no break. A suite case red on the clean branch is a defect of the suite, fixed in a
  commit of its own when the fix is in the test and cheap (rule 6 of the builder's standing
  rules), else filed as an item with the case kept as task 4's C167 line says.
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
