# The tests on main cut to the breaks worth catching

careful: yes, because the owner called it careful (2026-12-11 01:58 UTC), and the cut reaches four of his topics: "A pull request says green when it should not" (the tests of the green rules go or stay), "A change bends a ruling of the owner" (the guards of `docs/rulings/history.md`), "The landing lets through a change that should not land" (the landing level becomes the cut suite) and "A criterion's test is taken as its proof when it is not" (the tests of the proof of a criterion).

## Acceptance criteria

Size: full, because the cut reads 1,667 test functions in 22 folders and decides, for each, whether it stays.

1. Each test function on `main` at the task's base has one line in the record of the cut: kept with the topic of `flow.topics` it guards, kept for the two-release rule, kept as a guard that `docs/rulings/history.md` names, or removed with the reason it guards none of these. The pull request links the record.
   1. `tests/unit/board/duties/test_wakes.py::test_an_end_wake_uses_the_order_of_the_end_and_session_open` guards no topic.
   2. Its line says "removed: a wake order of the board, no topic".
   3. `tests/release/test_version.py::test_the_marketplace_clones_the_release_tag_over_https` has the line "kept: topic 12, the plugin does not load".
   - no test: the cut adds no test; `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/check_record.py` reads each of the 1,905 functions of `inventory.tsv`, the list of the base 66cc3a848, in one line of `record/*.tsv`, in a form of this criterion, checks each kept test on the branch and each removed one gone, and names each test of the branch that `inventory.tsv` does not hold: "the record holds 1905 tests: 654 kept, 1251 removed". Cases 1 and 2 are the line of `test_an_end_wake_uses_the_order_of_the_end_and_session_open` in `record/unit-board-guides.tsv`; case 3 is the line of `test_the_marketplace_clones_the_release_tag_over_https` in `record/levels.tsv`
2. A guard that `docs/rulings/history.md` names stays, or goes only with its replacement named on its line in the same commit: `tests/unit/settings/test_load.py::test_with_no_file_every_value_is_lems_default` stays, and `tests/unit/guides/test_rulings.py` passes on the branch.
   - no test: a guard that stays is a line of the record; `record/unit-settings-addons.tsv` keeps `test_with_no_file_every_value_is_lems_default` as "kept: guard of history.md", no guard goes, and `tests/unit/guides/test_rulings.py` passes in the unit level on the branch
3. A test that reads a record of the release before stays, by the two-release rule: a test that reads a `task.json` written in the form of Lem 0.4.27 and finds each old key is kept with the reason "two-release rule".
   - no test: a test that stays is a line of the record; 76 lines say "kept: two-release rule"; their words name the form of 0.4.27, the release before at 2c698fcc4, of 0.4.28, the release before 0.4.29 at 20d124433, of 0.4.29, the release before 0.4.30 at 1d26d3571, or of 0.4.30, the release of the base 66cc3a848: its records with no key of the owner's word, its journal waits and its `machine.toml` with `load.start`
4. Each main screen of the board keeps one browser case, whatever the lens says: a second case of the same screen goes by the lens like any other test.
   - no test: the browser level keeps 3 cases, `kept: main screen NAME` in `record/levels.tsv`, for the 7 screens a case of the base reached; the done view, the Checks tab and the Criteria tab had no case on the base, and `breaks.md` names them as not guarded
5. Each test level keeps at least one case, because a level with no case fails: the release level keeps its 2 tests.
   - no test: every level keeps cases on the branch, `measures.md`: gates 8, unit 735, model 35, histories 18, contract 20, journeys 79, hooks 19, browser 7, release 2
6. When two remaining tests catch the same break, one stays and the other goes with the reason "the same break as TEST".
   - no test: 15 lines of the record say "removed: the same break as TEST", each one whose kept test covers its inputs and its assertions, and `check_record.py` checks that each names a kept test; of two tests of one break, the one a landing runs stays (decision 22)
7. For each topic that a remaining test guards, at least one deliberate break of the code under `src/` makes a remaining test fail, and the break is reverted, so the branch changes no file under `src/`. The pull request lists each break: the topic, the file and line broken, and the test that failed.
   1. A builder makes `src/lem/model/landing/bar.py` read a deleted test with no reason as green.
   2. A remaining test of the bar fails.
   3. The builder reverts the line, and the pull request lists the break under topic 1.
   - no test: each break is reverted before a commit, so no test can hold it; `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/breaks.md` lists the 43 breaks, made at 54253d421, each with its topic, file and line, the kept tests that failed and the run's last line. The case is the break of `src/lem/model/landing/bar.py:100` (`Group.rejected`, which `reasons` reads), which fails `tests/unit/landing/test_bar.py::test_a_reason_the_review_did_not_find_is_named_as_none_given`
8. A topic for which no deliberate break makes a remaining test fail is a defect of the cut: the lead puts back a test of that topic before the landing. A topic that had no test before the cut is named in the pull request as not guarded, with no new test.
   - no test: `breaks.md`, its second and third parts: each part no kept test catches, run on the base clean first (decision 14); the one base test that caught a break came back (decision 22), and the rest are named as not guarded
9. Each removed test carries its lens reason under `## The bar` of the plan, so the review reads why it went; the pull request may be not green for these deletions, by the owner's word of 2026-12-11.
   - no test: `## The bar` of this plan has a line for each of the 181 files with a removed test and each of the 101 files deleted under `tests/`, 234 lines, which a script compared to the record and to the diff from 66cc3a848: 0 missing
10. The pull request gives, for the base and the branch, the count of `def test_*` functions, the count of collected cases of each level, and the time of each level, each with the command that gave it, measured the same way on both, at a load below the load gate: the base has 1,667 functions.
   - no test: `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/measures.md`, the first two bases and the branch, by the same commands: 1,667 functions and 2,602 cases in 551.63 s on the first base 2c698fcc4, 1,813 functions and 2,787 cases in 849.09 s on the base 20d124433, 626 functions and 923 cases in 296.94 s on the branch at 139fd938e; the base it merges onto, 66cc3a848, has 1,905 functions, with no run of its levels, and the branch's tip after the fixes of review 2 and the rebases onto 21a8bf27f, b9f2ebcc8 and 66cc3a848 holds 654 (decisions 28 to 36)
11. The branch adds a backlog item for the later read of `feature/new-suite-from-the-merged-list` by the same lens, to start after the suite's last part lands.
   - no test: the item is a file, `docs/backlog/the-tests-of-the-new-suite-read-by-the-lens-of-a-break-worth-catching.md`, which the branch's diff shows
12. The landing level, `.venv/bin/python -I -B tests --level landing`, is green on the branch, the gates over `tests/` too: a helper module that only removed tests used goes with them, and one that a kept test imports stays.
   - no test: the landing level itself, run on the branch at 6933162c8 through `lem fence -- '.venv/bin/python -I -B tests --level landing'`: "total: collected 836, passed 836, skipped 0, failed 0", the gates 8 of 8 among them


## How it works

Each test function on `main` at 66cc3a848, the task's base, gets one line of the record, in this
order of questions.
The first answer that fits is its line.

```mermaid
flowchart TD
  A["A test function on main"] --> B{"Does docs/rulings/history.md name it, or its whole file?"}
  B -->|"yes"| K1["kept: guard of history.md"]
  B -->|"no"| C{"Does it read a record of the release before?"}
  C -->|"yes"| K2["kept: two-release rule"]
  C -->|"no"| D{"Is it the only browser case of a main screen?"}
  D -->|"yes"| K3["kept: main screen NAME"]
  D -->|"no"| E{"Is it the last case of its level?"}
  E -->|"yes"| K4["kept: the one case of level NAME"]
  E -->|"no"| F{"Does a break that harms a topic make it fail?"}
  F -->|"no"| R1["removed: WHAT IT CHECKS, no topic"]
  F -->|"yes"| G{"Does a kept test fail on that same break?"}
  G -->|"yes"| R2["removed: the same break as TEST"]
  G -->|"no"| K5["kept: topic N, WHAT"]
```

A test is kept for a topic when its reader can name one change of the code under `src/` (or of
an agent's text under `skills/` or `agents/`, card O14a, or of a file of the plugin that topic 12
names, `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` or `hooks/hooks.json`,
question 5 of the plan talk) that harms that topic as its sentence in `flow.topics` says, and the
test fails on that change. When the reader cannot name such a change,
the test goes. The merged list of 2026-12-08 (`merged-list.md` in the task directory, a copy of
`.claude/reviews/2026-12-08/minimal-suite/merged-list.md`) maps 317 behaviors to their topics: a
test of a behavior in that list with a topic number is read against that topic first.

The record is one folder in git beside this plan,
`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/`:

- `inventory.py` lists each `def test_*` of a `tests/` folder by an AST walk, as
  `PATH::NAME` or `PATH::CLASS::NAME`, one line each.
- `inventory.tsv` is its output on the base, 66cc3a848, 1,905 lines: the 1,667 functions of
  2c698fcc4, where the cut began; the 152 that 20d124433 added or renamed after it, less the 6
  old names (decision 26 of `lem decisions list`); the 19 that 1d26d3571 added or renamed
  after 20d124433, less the 4 old names (decision 28); the 33 that 297610555 added after
  1d26d3571 (decision 29); the 7 that d213bc014 added after 297610555 (decision 30); the 8
  that 86534c506 added or moved after d213bc014, less the 8 of
  `tests/unit/landing/test_spacing.py`, which it deleted (decision 31); the 5 that
  2d18132a2 added after 86534c506 (decision 32); the 19 that 0f438e729 and 788fb5050
  added after 2d18132a2 (decision 33); the 5 that 21a8bf27f added after 788fb5050
  (decision 34); the 7 that b9f2ebcc8 added after 21a8bf27f (decision 35); and the 1 that
  66cc3a848 added after b9f2ebcc8 (decision 36).
- `record/AREA.tsv` holds the lines of one plan task: the test, a tab, and its line
  (`kept: topic 12, the plugin does not load`, `removed: a wake order of the board, no topic`).
- `check_record.py` fails when a line of `inventory.tsv` has no line or two in `record/`, when a
  line has no form of the chart above, when a kept test is not in the branch's `tests/`, when
  a removed test still is, or when a test of the branch's `tests/` is not in `inventory.tsv`.
- `measures.md` holds the counts and the times of criterion 10, base and branch.
- `breaks.md` holds each deliberate break of criterion 7 and the topics of criterion 8.
- `mutants.md` holds the mutants of `src/lem/model/landing` that live after the cut (card O6a).

## How it holds the load

1,667 functions in 22 folders go to the tester's one run 2, in five areas of 247 to 400 functions
each (tasks 2 to 6), one after the other: it reads one area whole, writes that area's record file
and commits it before it reads the next. It reads by file, and writes one line for each function
it read. `check_record.py` shows that no function is missing and none has two lines, whatever a
tester's reading missed. A base suite whose tests run through subclasses (card O9a) is one AST
function, listed once with the subclasses that run it.

## Tasks

Who does each task (question 2 of the plan talk, decision 15 of `lem decisions list`, by the
gate on the ruling "On the standard track a tester, `lem-tester`, writes the tests, and a builder
writes code only"): task 1 is a code task for one builder, "tests after", since its scripts are
code. Tasks 2 to 7 are the tester's run 2, one run of one agent, in that order; its brief names
them, their criteria and the builder's report of task 1. Rule 7 of the tester's rules makes each
removal its act, with its reason under `## The bar`. The tester changes no file of the
application: each deliberate break of task 7 is reverted before any commit, and a comment under
`src/` that names a removed test goes into its report for the polish pass (decision 5). Each
criterion's line under it in the plan is `- no test: REASON`, with the check that holds it
instead (`check_record.py`, `tests/unit/guides/test_rulings.py`, `breaks.md`, `measures.md`).

1. **The inventory, the base's measures and the backlog item.** Criteria 1 (the record's form), 10
   (the base half) and 11. Tests after: its criteria are held by the record, the measures and
   the item, and its run 2 is the cut of tasks 2 to 7. Files: `inventory.py`, `inventory.tsv`,
   `check_record.py`, `shared.tsv`, `measures.md` of the record's folder, and one new item in
   `docs/backlog/`.
   - `shared.tsv` (question 3 of the plan talk): each file under `tests/` that a file of another
     plan task's folders imports, with the names it imports, and each file under `tests/` that
     a module of `tests/` reads by its path (a `Path`, `open` or `read_text` of a string that
     names it), found by `inventory.py` with an AST walk of the imports and a search of the
     paths.
   - `inventory.py` and `check_record.py` pass the gates (ruff and pyrefly hold every Python
     file of the checkout).
   - `measures.md`, base half: the count of `def test_*` (1,667), and for each level of
     `tests/levels.py` (`gates`, `unit`, `model`, `histories`, `contract`, `journeys`, `hooks`,
     `browser`, `release`) its collected count and its wall time, each level by its own
     `.venv/bin/python -I -B tests --level NAME` (card O16a), each run started through `lem
     fence --` so that it starts below the load gate, with the load at its start. The clock and
     the load are read inside the fence, after its wait (question 9 of the plan talk), as one
     quoted line for the shell: `lem fence -- 'sysctl -n vm.loadavg; /usr/bin/time -p
     .venv/bin/python -I -B tests --level NAME'`. `measures.md` gives the load that line
     printed and the `real` of `time`, never a clock around `lem fence`. The same method runs
     again in task 7.
   - The backlog item: the later read of `feature/new-suite-from-the-merged-list` by the same
     lens, after the suite's last part lands; it names the queued task `suite-tests-read-by-the-lens`,
     which holds that read.
   - No other agent of the task runs while it measures.
2. **The cut of `tests/unit/landing/`** (400 functions). Criteria 1 to 6, 9 and 12. The tester's run 2.
   Files: `tests/unit/landing/**`, `record/unit-landing.tsv`.
3. **The cut of the levels `model`, `histories`, `contract`, `journeys`, `browser`, `hooks`,
   `release` and `gates`** (338 functions). Criteria 1 to 6, 9 and 12. The tester's run 2. Files:
   `tests/model/**`, `tests/histories/**`, `tests/contract/**`,
   `tests/journeys/**`, `tests/browser/**`, `tests/hooks/**`, `tests/release/**`,
   `tests/gates.py`, `record/levels.tsv`.
4. **The cut of `tests/unit/task/`, `owner/`, `criteria/`, `asks/` and `sessions/`** (375
   functions). Criteria 1 to 6, 9 and 12. The tester's run 2. Files: those
   folders, `record/unit-task-owner.tsv`.
5. **The cut of `tests/unit/settings/`, `addons/`, `core/` and `cli/`** (307 functions). Criteria 1
   to 6, 9 and 12. The tester's run 2. Files: those folders,
   `record/unit-settings-addons.tsv`.
6. **The cut of `tests/unit/board/`, `scan/`, `guides/`, `texts/` and `plannotator/`** (247
   functions). Criteria 1 to 6, 9 and 12. The tester's run 2. Files: those
   folders, `record/unit-board-guides.tsv`.
7. **The shared helpers, the deliberate breaks, the mutants and the branch's measures.** Criteria
   1, 7, 8, 10 and 12. The tester's run 2. Files: `tests/fakes/**`,
   `tests/fixtures/**`, `tests/conftest.py` and the modules at the root of `tests/`, a test of
   the base put back by criterion 8, `breaks.md`, `mutants.md`, `measures.md`. A break under
   `src/`, `skills/` or `agents/`, or of a file of the plugin, is reverted before its commit.
   - Topic 12 has its parts in the plugin's own files (question 5 of the plan talk): the tag the
     marketplace entry clones (`.claude-plugin/marketplace.json`, which
     `tests/release/test_version.py::test_the_marketplace_clones_the_release_tag_over_https`
     reads) and the hooks the plugin registers (`hooks/hooks.json`, which the guard of
     `tests/hooks/test_manifest.py` reads). Each gets a break of that file, and `breaks.md` names
     it as a break of the plugin's file, apart from the break under `src/` that criterion 7 asks
     of each topic a kept test guards. A part that no break of `src/` reaches is said so there,
     and no break of `src/` is claimed for it.
   - A shared helper that no kept test imports goes; a module that `tests/__main__.py` or
     `tests/levels.py` imports stays (card O18a). The files and names of `shared.tsv` are read
     here, on the final set of kept tests, and a file that code reads by its path stays while
     that code stays.
   - A test that comes back from the base (criterion 8) comes back with each helper it imports
     from the base, a file or a name that a cut task removed too.
   - Last, each level's folder collects with no error (`.venv/bin/python -I -B -m pytest
     --collect-only -q` on it, through `lem fence --`), journeys and browser too, which the
     landing level runs only in part.
   - `check_record.py` passes.
   - The breaks: one for each part of a topic (card O12a; topic 1 has four: a failed check, a
     must-fix, a changed criterion, a lowered bar), each a change of one place that harms that
     part, the kept tests of that topic run on it, the test that failed written down, and the
     change reverted. Criterion 7's case is one of them: `reasons` in
     `src/lem/model/landing/bar.py` lets a lowered bar with no reason (a deleted test) through
     as green. A second break of the same part lets through a lowered bar whose reason the
     review does not hold (card O5a). A break of what the reviewer finds is in the code that
     reads the review, not in the reviewer's text (card O13a).
   - A part for which no kept test fails: the same break runs once more on the base's tests, in a
     throwaway worktree of the base commit with the same change laid over it (question 4 of the
     plan talk). That selection runs on the base clean first, with no break (decision 14 of `lem
     decisions list`, by the gate). Only a node that passes clean and fails with the break
     counts, by pytest's node ids and not by the record's AST rows; a run with a collection
     problem or a fault of the machine (no Chromium) gives no answer, and runs again once the
     fault is put right. Such a node of the base is lost coverage: the function that runs it comes
     back from the base, as a case that runs (a function of a base suite with the subclass that
     runs it, card O9a; a method with its class), its line in the record becomes `kept`, and the
     break runs again on the branch until a kept test fails (criterion 8). No such node: the
     part is named in `breaks.md` as not guarded, with the base's run as its proof,
     and gets no new test.
   - One mutation run of `src/lem/model/landing` with `mutmut` as `pyproject.toml` sets it, and
     each mutant that lives written into `mutants.md` (card O6a): each one mutmut calls
     `survived`, and each one it calls `no tests`, which no test of the mutation run's selection
     (`tests/unit/landing`, `tests/model`, `tests/histories`) reaches (question 10 of the plan
     talk, decision 13 of `lem decisions list`, by the gate). `mutants.md` lists the two kinds apart, with their counts.
   - The branch half of `measures.md`, by the method of task 1, while no other agent of the task
     runs.

The landing writes the pull request's notes from `report.md` and the review
(`stages/land.md`, step 6), and reads no file of the record by itself (question 11 of the plan
talk). So the lead's `report.md`, after task 7, carries what the criteria ask the pull request to
give:

- under "the tests", which `stages/land.md`, step 6, copies into `notes.md` as `## The tests`
  (decision 12 of `lem decisions list`, by the gate), beside the removed cases: the record's
  folder by its path (criterion 1), the table of
  `measures.md`, base and branch, each line with its command (criterion 10), and the list of
  `breaks.md`, each break with its topic and part, its file and line, and the test that failed,
  then each part and screen named as not guarded (criteria 7 and 8, cards O1a and O19a);
- under "the criteria": each criterion's `- no test:` line with the file that holds it;
- under "not verified": the counts of `mutants.md`, survived and no tests, with its path, and the
  plan's "What it will not verify";
- under "worth a look", for the cleanup of card O15a: at the review's stop, the owner's merge
  with the findings filed commits one backlog item for each open must-fix
  (`src/lem/app/landing/stop_files.py`), and those items are the ones the branch adds under
  `docs/backlog/` beyond the item of criterion 11, which the pull request lists under
  `## Filed in the backlog` by itself. The line names them as the ones a later commit removes.

The landing waits for a release of Lem that writes the lowered bars one entry for each file
(question 1 of the plan talk, decision 16 of `lem decisions list`, by the personas). The
installed Lem 0.4.28 writes one line for each entry of the review's list
(`src/lem/app/landing/pr_checks.py::lowered_lines`) and one reason at the head for each entry
whose reason the review does not hold (`bar.reasons` through `green.py` and `pr_head.verdict`),
sends the body whole to GitHub, which refuses one over 65,536 characters, and on that refusal
keeps nothing and tries again (`src/lem/ports/faults.py`). So:

- the build goes on now, to the report, as the owner asked;
- the fix is a task of its own: Lem writes the lowered bars one entry for each file, in the body,
  at its head and in the items of the review's stop. The lead names it under "outside defects"
  of `report.md` with these facts, and the task's session puts it to the owner for his yes, as
  the session opened `suite-tests-read-by-the-lens` (card O17a);
- the report's "held" names the release it waits for, and the task waits `blocked` before its
  landing, with that line, until `lem version` gives a release that carries the fix. The owner
  gives the word for that release.

The tester's run 2 takes tasks 2 to 6 one after the other, each area's record file and its
commit before the next, with ruff and pyrefly on that area's paths; task 7 runs the gates whole.

## What each cut task holds to

- A test that `docs/rulings/history.md` names stays. A guard named as a whole file keeps the whole
  file (card O10a). A guard never goes as a duplicate (card O8a). A guard may go only with its
  replacement named on its line in the same commit; this plan replaces none.
- A test that reads a record of the release before stays, whatever it asserts (card O11a).
- The browser level: each case that is the only one of a main screen stays, with the line
  `kept: main screen NAME` (card O7a), and the line of a kept browser test names each screen it
  goes through (card O2a). The questions "the only browser case of a main screen" and "the last
  case of its level" of the chart are answered against the kept set, never against the base
  (question 7 of the plan talk): before any other line of its browser files, task 3 picks one
  survivor for each screen of the ten that a case of the base reaches (Activity, which both
  `tests/browser/test_kept.py::test_every_act_and_way_in_works_at_each_width_in_light_and_dark`
  and the phone scenes of `tests/browser/test_room.py` reach, keeps one of them), the case that
  reaches the most screens not yet picked, the one with fewer cases of pytest on a tie, and
  writes their lines first. Only then are the other browser cases read by the lens. A level's
  last case is picked the same way, after the rest of its lines. A screen of the ten with no case on the base is named in `breaks.md`
  as not guarded, with no new test (cards O1a, O19a): the done view and the Checks tab.
- Each level keeps at least one case (criterion 5); the release level keeps its 2 tests.
- Two kept tests that the tester finds to catch the same break: one stays, and the other goes with
  `removed: the same break as TEST` (criterion 6).
- A helper inside the task's folders (a `conftest.py`, a `given.py`) goes when no kept test uses
  it, and stays when one does. A shared helper (`tests/fakes/`, `tests/fixtures/`,
  `tests/conftest.py`, the modules at the root of `tests/`) is task 7's.
- A file of the task's folders that `shared.tsv` names (question 3 of the plan talk) is a shared
  helper too: a file outside the task's folders imports it (`tests/contract/test_stop_merge_push.py`
  imports `stopped` from `tests/unit/landing/test_stop_merge.py` and `workspace` from
  `tests/unit/task/spaces.py`), or code reads it by its path (`tests/words.py` reads
  `tests/unit/texts/word_limits.toml`). The cut task reads its test functions by the lens and
  removes those that go, but keeps the file and each name that `shared.tsv` lists for it; task 7
  removes such a file or name when no kept test imports it and nothing reads it by its path.
- A comment under `src/`, in `pyproject.toml` or in `skills/lem/assets/lem.css` that names a
  removed test as the holder of a rule goes into the tester's report as a sentence its cut made
  false, with its file and line (card O3a, decision 5); nothing under `src/` changes in its run.
- The tester's report gives one line for each file it cut, `- PATH: REASON`, the reason in a
  few words with the record's file named (card O4a), and commits those lines under `## The bar`
  with the removal (rule 7 of the tester's rules).
- It runs the remaining tests of its folders through `lem fence --`, and ruff and pyrefly on its
  paths.

## Decisions of the plan

1. **Topic 6, "A change bends a ruling of the owner", keeps the guards that
   `docs/rulings/history.md` names, the cases of `tests/unit/guides/test_rulings.py`, and each test
   that fails when a change breaks the rule of a bullet of `docs/rulings/rulings.md`** (question 6
   of the plan talk). Its line names the bullet by its bold sentence: `kept: topic 6, BULLET`.
   `tests/unit/texts/test_word_counts.py::test_each_text_for_agents_is_within_its_ceiling_and_the_total`
   stays so, for the bullet that makes each line of `word_limits.toml` a soft limit with a ceiling
   at two times it. A test of a behavior that a bullet only names, whose failure breaks no rule of
   the bullet, is read against the other topics, and goes when it reaches none. Two tests of one
   bullet's rule take criterion 6: one stays. It rests on the topic's own sentence: a ruling in
   `rulings.md` is reopened only by asking him, and a change of the code that stops holding its
   rule reopens it with no ask. Undo: read the tests kept for a bullet against the other topics,
   and remove each that reaches none.
2. **The record is in git beside this plan**, so that the pull request links it and it stays after
   the worktree goes. Undo: remove the folder; the plan's `## The bar` keeps one line per file.
3. **The five cuts run one after the other**, in the tester's one run 2 (question 2 of the plan
   talk). A file of a folder that another folder imports, or that code reads by its path, is
   task 7's to remove (`shared.tsv`, question 3 of the plan talk): its owner is the task that
   sees every kept test. Undo: none needed; the commits are by path.
4. **The measures of criterion 10 run every level twice**, on the base in task 1 and on the branch
   in task 7. This is the one place where an agent of the task runs the whole suite, because the
   criterion asks for the time of each level. Undo: none; it changes no file of the suite.
5. **A comment under `src/` that names a removed test changes (card O3a)**, though criterion 7
   says that the branch changes no file under `src/`. His yes kept card O3a, and the criterion's
   clause is about the deliberate breaks, which are all reverted. The tester writes no file of the
   application (question 2 of the plan talk), so its report names each such comment, and the
   landing's polish pass, whose list holds "a comment made false", changes it. Undo: revert those
   comment lines and list them as defects outside the task (card O3b).
6. **The case of criterion 7 is built as written**: `bar.reasons` reads a lowered bar with no
   reason, which is what a deleted test is in the review's list, as green. Card O5a's case
   is a second break of the same part. Read in `src/lem/model/landing/bar.py`, `reasons`.
   The two breaks and the kept test each must fail (question 8 of the plan talk):
   - criterion 7's: the filter of `reasons` becomes `one.holds is not True and one.reason is not
     None`, so a bar with no reason drops out and reads as green. The named guard
     `test_a_lowered_bar_the_review_does_not_hold_is_a_reason_on_both_tracks` passes on it, since
     its `SKIPPED` gives a reason; `tests/unit/landing/test_bar.py::test_a_reason_the_review_did_not_find_is_named_as_none_given`
     fails, since it gives `reason=None` and unpacks one reason. That test is kept for topic 1,
     a lowered bar, and is no duplicate of the guard by criterion 6: the two fail on different
     breaks.
   - card O5a's: the filter becomes `one.holds is None`, so a bar whose reason the review does
     not hold reads as green. The guard fails on it (`SKIPPED` has `holds=False`).
7. **The extra kept lines** `kept: main screen NAME` (card O7a) and `kept: the one case of level
   NAME` (criterion 5) are forms of the record beside the four of criterion 1.
8. **The tester makes the deliberate breaks of task 7**, where criterion 7's case says "a
   builder" (question 2 of the plan talk). The tester is started as a builder is
   (`spawn-builder`) and keeps the builder's standing rules that its file names; the rule of criterion 7 (a
   break that a kept test fails, reverted, listed in the pull request) does not change. Its rule
   "you change no file of the application" holds by commit: each break is reverted before any
   commit, so no commit of the tester changes a file under `src/`, `skills/`, `agents/` or the
   plugin's. Undo: a builder takes task 7's breaks, the mutants and the branch's measures after
   the tester's run 2.

## What it will not verify

- That each removed test guards nothing: the breaks check the kept tests, one break for each part
  of a topic, and not every defect a removed test could have caught.
- Two tests of two areas that catch the same break: the tester reads one area at a time.
- The tests that `feature/new-suite-from-the-merged-list` and its part branches add: the task
  `suite-tests-read-by-the-lens` reads them after the suite lands.
- Times taken at two moments of the machine's load: both runs start below the load gate, and
  `measures.md` gives the load at each start, but other work of the machine may still differ.

## Plan talk

Who argued the plan:

- the reviewer: Codex, model GPT 6.2 Sol, effort high, as its pane's status line showed them
  (the seat `codex/gpt-6.2-sol:high` from `.lem/settings.toml`); another family than the
  defender's;
- the defender: Claude Code, model Opus 5.5, effort high, as its pane's status line showed them.

Seven turns, eleven questions in the reviewer's first list; the turns are in `talk-turns.md` of
the task directory.

The list, as the reviewer numbered it:

1. **The body of the pull request for about 1,500 deletions.** Open. The reviewer:
   `src/lem/app/landing/pr_checks.py::lowered_lines` writes one line for each entry of the
   review's list, `pr_head.verdict` repeats each reason the review does not hold, and a sample
   of 600 such entries came to 82,199 characters, past GitHub's 65,536. The defender confirmed it
   in the code: `forge_gh_pulls.py` sends the body whole, and `prompts/review.md` step 7 makes
   each function removed from a file that stays an entry of its own (168 test files, 1,667
   functions on the base). Every way out changes direction O4a or needs a change under `src/`,
   which `task.md` puts out of this task, so `stages/plan.md`, step 5, takes it. The gate held
   it (no ruling on the size of a pull request's body); a check of the panel's brief added that
   the head repeats each reason not held (`green.py:163`), that a refused body is retried with
   nothing kept (`src/lem/ports/faults.py`), and that the landing uses the installed release.
   The personas (developer and teammate, Opus each, one family) both picked C, sure: a fix of
   Lem's text by file lands first in a task of its own and a release, and this task's landing
   waits, blocked, for it (decision 16 of `lem decisions list`). Written into the paragraph
   "The landing waits for a release of Lem" after task 7.
2. **Who can do the cuts under the build rules.** A design choice. Repaired once (c2b37e214):
   each task became a job on the tests, by a line of its brief, with no tester run. The
   reviewer held it: `agents/lem-builder.md` gives a plan section's tests to the tester, and only
   the landing's jobs of rule 3 edit a test; a brief adds no eighth job. The defender had no
   refutation. Kept: the job on the tests by the brief's line (`## Tasks`, first paragraph).
   Reversed: the work goes to an agent whose job edits tests. Decided by the gate on the ruling "On the standard track a tester, `lem-tester`, writes the tests, and a builder writes code only": the reversed one, the tester's run 2 (decision 15 of `lem decisions list`).
3. **A file one folder imports from another, or code reads by its path.** Settled at the cause
   (7f0ef9060): decision 3 changed, and such a file is task 7's, listed in `shared.tsv` by task 1.
   Its hold (a picture `tests/fixtures/board/beside.py::lay` reads by a built path) was refuted:
   `PICTURES` names both files as literal strings, and `tests/fixtures/**` is task 7's. Settled
   by the two, not checked by the review.
4. **Lost coverage against a break the base never caught.** A design choice. Repaired once
   (89d8f445a): a break no kept test fails runs on the base's tests, and the failed nodes decide.
   The reviewer held it, a layer over criterion 8's restore rule: a node can fail for a missing
   Chromium (`tests/browser/conftest.py::window`) and a collection problem has no failed node
   (`tests/conftest.py::Lines`), and neither is a failure of the break. The defender had no
   refutation. Kept: the base run as written. Reversed: the base is run clean first, and only a
   node that passes clean and fails with the break counts. Decided by the gate, checkable: the reversed one (decision 14).
5. **Topic 12's parts in the plugin's files.** Settled at the cause (94d7c90c9): the lens's
   places hold `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` and
   `hooks/hooks.json`, and `breaks.md` names those breaks apart. The reviewer added that
   `src/lem/kernel/release.py::running` gives topic 12 a break under `src/` too. Settled by the
   two, not checked by the review.
6. **Topic 6 and the tests of an active ruling.** Settled at the cause (dcec4aff3): decision 1
   changed, and topic 6 keeps a test that fails when a change breaks the rule of a bullet of
   `docs/rulings/rulings.md`. Its hold (two word-count cases of one bullet) was refuted:
   criterion 6 removes one only for the same break, and the two catch two
   (`tests/words.py::findings`). Settled by the two, not checked by the review.
7. **The last browser case of a screen.** Settled at the cause (8696713f6): the survivor of
   each screen and of each level is picked against the kept set first. Settled by the two, not
   checked by the review.
8. **The kept test that fails criterion 7's break.** Settled (4f42c8bde): decision 6 names both
   filters of `bar.reasons` and the kept test that fails on each,
   `test_a_reason_the_review_did_not_find_is_named_as_none_given` for the bar with no reason.
   Settled by the two, not checked by the review.
9. **What the clock measures.** Settled at the cause (7fd809b48): the load and `time` run inside
   the fence, as one quoted line for the shell. Settled by the two, not checked by the review.
10. **A mutant with no tests.** A design choice. Repaired once (9d0a29457): `mutants.md` lists
    `survived` and `no tests` apart. The reviewer held it: the plan says "no kept test reaches",
    and mutmut's `no tests` means no test of the run's selection (`pyproject.toml`,
    `[tool.mutmut]`). The defender had no refutation. Kept: the plan's words. Reversed: the words
    of mutmut's selection. Decided by the gate, checkable: the reversed one (decision 13).
11. **How the evidence reaches the pull request.** A design choice. Repaired once (11481b39d):
    the lead's `report.md` carries the record, the measures, the breaks, the mutants and the
    cleanup of card O15a. The reviewer held it, a layer over `stages/land.md`, step 6: the plan
    puts the breaks and the measures under "what the owner gets", which no heading of
    `notes.md` takes. The defender refuted three of the four routes (`pr_criteria.full`,
    `## Worth a look`, `## Not done`) and not the fourth. Kept: the report's parts as written.
    Reversed: the breaks and the measures under a heading of `notes.md`. `stages/plan.md`,
    step 5: decided by the gate, checkable, the reversed one, under the report's "the tests" (decision 12).

Mechanisms a repair added, each with the decision it sits on and the reviewer's word:
`shared.tsv` (decision 3, changed: at the cause); the run of a break on the base's tests
(criterion 8: held, a layer over it); the breaks of the plugin's files (card O14a and topic 12:
at the cause); the report's lines for the pull request (`stages/land.md`, step 6: held, a layer
over it).

No question was raised after the first turn, and no addition was refused as unpriced.

What changed in the plan, by question and by task: `## Tasks`, its first paragraph and each
task's mark (2); task 1's `shared.tsv`, task 7's helpers and collection, "What each cut task
holds to" and decision 3 (3); task 7's restore of a part with no failing test (4); the lens in
"How it works" and task 7's break of the plugin's files (5); decision 1 (6); the browser bullet
of "What each cut task holds to" (7); decision 6 (8); task 1's measures (9); task 7's mutants (10);
the report's lines after task 7 (11).

## The bar
- `tests/unit/landing/filed_story.py`: a helper module that no kept test imports (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`)
- `tests/unit/landing/moved_owner.py`: a helper module that no kept test imports (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`)
- `tests/unit/landing/releases.py`: a helper module that no kept test imports (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`)
- `tests/unit/landing/shell_notice.py`: a helper module that no kept test imports (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`)
- `tests/unit/landing/test_autonomous_pull.py`: 6 of its 8 tests go by the lens; 6 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`
- `tests/unit/landing/test_bar.py`: 4 of its 10 tests go by the lens; 4 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv` and `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`
- `tests/unit/landing/test_base_rebuild.py`: the whole file: 15 of its 15 tests go by the lens; 15 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`
- `tests/unit/landing/test_browser_place.py`: the whole file: 2 of its 2 tests go by the lens; 2 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`
- `tests/unit/landing/test_carry.py`: 15 of its 39 tests go by the lens; 15 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`
- `tests/unit/landing/test_explainer_page.py`: the whole file: 13 of its 13 tests go by the lens; 13 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`
- `tests/unit/landing/test_green.py`: 11 of its 27 tests go by the lens; 11 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`
- `tests/unit/landing/test_lent_place.py`: 10 of its 11 tests go by the lens; 10 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`
- `tests/unit/landing/test_merge_fold.py`: 2 of its 3 tests go by the lens; 2 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`
- `tests/unit/landing/test_places.py`: 9 of its 11 tests go by the lens; 9 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`
- `tests/unit/landing/test_pull_request_explainer.py`: the whole file: 17 of its 17 tests go by the lens; 17 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`
- `tests/unit/landing/test_review.py`: 24 of its 54 tests go by the lens; 24 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`
- `tests/unit/landing/test_review_must.py`: 5 of its 10 tests go by the lens; 5 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`
- `tests/unit/landing/test_review_stop.py`: 15 of its 33 tests go by the lens; 14 guard no topic, no ruling and no record of the release before, 1 catches the same break as a kept test; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`
- `tests/unit/landing/test_review_stop_retry.py`: 2 of its 5 tests go by the lens; 2 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`
- `tests/unit/landing/test_short_body.py`: 4 of its 8 tests go by the lens; 4 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`
- `tests/unit/landing/test_should_items.py`: 5 of its 6 tests go by the lens; 5 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`
- `tests/unit/landing/test_start.py`: 14 of its 21 tests go by the lens; 14 guard no topic, no ruling and no record of the release before; `test_any_other_run_that_holds_no_more_on_the_tip_names_its_why` stays, as the one case a landing runs that fails when `checks.holds` takes a red run (task 7, `breaks.md`, decision 22); each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`
- `tests/unit/landing/test_stop_answer.py`: 8 of its 18 tests go by the lens; 8 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`
- `tests/unit/landing/test_stop_diff.py`: the whole file: 4 of its 4 tests go by the lens; 4 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`
- `tests/unit/landing/test_stop_line.py`: the whole file: 1 of its 1 tests go by the lens; 1 guards no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`
- `tests/unit/landing/test_stop_list.py`: 3 of its 9 tests go by the lens; 3 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`
- `tests/unit/landing/test_stop_merge.py`: 13 of its 32 tests go by the lens; 13 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv` and `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`
- `tests/unit/landing/test_stop_merge_read.py`: 10 of its 13 tests go by the lens; 10 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`
- `tests/unit/landing/test_stop_report.py`: the whole file: 2 of its 2 tests go by the lens; 2 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`
- `tests/unit/landing/test_test_run_limit.py`: 5 of its 7 tests go by the lens; 5 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`
- `tests/unit/landing/test_two_counts.py`: 5 of its 17 tests go by the lens; 5 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv` and `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`
- `tests/unit/landing/uncovered_story.py`: a helper module that no kept test imports (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-landing.tsv`)
- `tests/browser/test_explainers.py`: the whole file: 1 of its 1 tests go by the lens; 1 guards no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`
- `tests/browser/test_kept.py`: the whole file: 2 of its 2 tests go by the lens; 2 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`; its `SETTLED`, which `tests/browser/test_room.py` imported, moved into that file
- `tests/browser/test_pictures.py`: 8 of its 9 tests go by the lens; 8 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`
- `tests/browser/test_room.py`: 2 of its 3 tests go by the lens; 2 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`
- `tests/contract/suites/forge.py`: 7 of its 9 tests go by the lens; 7 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`
- `tests/contract/suites/git.py`: the whole file: the 38 methods of GitContract, which no subclass runs, go by the lens, and no file imports the suite (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`)
- `tests/contract/suites/outside.py`: the whole file: the 4 methods of its three suites go by the lens, and with HarnessContract's one method gone, TestClaudeHarness in tests/contract/test_harness.py, which ran only that method, goes with it (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`)
- `tests/contract/suites/plannotator.py`: the whole file: the 10 methods of its four suites go by the lens (SessionInboxContract read as run by InstalledInbox on feature/new-suite-from-the-merged-list), and no file of main imports it (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`)
- `tests/contract/suites/terminal.py`: the whole file: the 7 methods of TerminalContract, which no subclass runs, go by the lens, and no file imports the suite (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`)
- `tests/contract/test_harness.py`: 30 of its 33 tests go by the lens; 30 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv` and `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`
- `tests/contract/test_stop_merge_push.py`: 4 of its 7 tests go by the lens; 4 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`
- `tests/histories/test_cutoffs.py`: 2 of its 5 tests go by the lens; 2 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`
- `tests/histories/test_endings.py`: 2 of its 4 tests go by the lens; 2 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`
- `tests/histories/test_merge_calls.py`: 2 of its 6 tests go by the lens; 2 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`
- `tests/histories/test_moved.py`: 3 of its 5 tests go by the lens; 3 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`
- `tests/histories/test_owner_merge.py`: 1 of its 5 tests go by the lens; 1 guards no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`
- `tests/histories/test_plain.py`: 2 of its 3 tests go by the lens; 2 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`
- `tests/histories/test_run_counts.py`: 1 of its 2 tests go by the lens; 1 guards no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`
- `tests/hooks/test_corrections.py`: 5 of its 15 tests go by the lens; 5 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`
- `tests/journeys/landing/test_checks.py`: 18 of its 32 tests go by the lens; 18 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`
- `tests/journeys/landing/test_fast_track.py`: 2 of its 3 tests go by the lens; 2 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`
- `tests/journeys/landing/test_review.py`: 20 of its 31 tests go by the lens; 20 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`
- `tests/journeys/landing/test_review_stop.py`: 1 of its 2 tests go by the lens; 1 guards no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`
- `tests/journeys/test_server.py`: 4 of its 6 tests go by the lens; 4 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`
- `tests/journeys/test_server_slice.py`: 3 of its 6 tests go by the lens; 3 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`
- `tests/journeys/test_skeleton.py`: 5 of its 14 tests go by the lens; 5 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`
- `tests/model/test_approval.py`: 3 of its 8 tests go by the lens; 3 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`
- `tests/model/test_carry.py`: 1 of its 9 tests go by the lens; 1 guards no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`
- `tests/model/test_due.py`: 4 of its 6 tests go by the lens; 4 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`
- `tests/model/test_green.py`: 2 of its 6 tests go by the lens; 2 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`
- `tests/model/test_reads.py`: 1 of its 2 tests go by the lens; 1 guards no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`
- `tests/model/test_start.py`: 3 of its 6 tests go by the lens; 3 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`
- `tests/model/test_words.py`: the whole file: 10 of its 10 tests go by the lens; 10 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`
- `tests/unit/asks/talk_pages.py`: helper names that no kept test uses any more go; no test case goes (task 7's sweep of the helpers)
- `tests/unit/asks/test_explainer_asks.py`: 15 of its 19 tests go by the lens; 14 guard no topic, no ruling and no record of the release before, 1 catches the same break as a kept test; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv` and `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/asks/test_fold_charts.py`: the whole file: 3 of its 3 tests go by the lens; 3 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv` and `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/asks/test_moved_ask.py`: 14 of its 19 tests go by the lens; 14 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/asks/test_moved_session.py`: 4 of its 6 tests go by the lens; 4 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/criteria/asking.py`: a helper module that no kept test imports (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`)
- `tests/unit/criteria/test_show.py`: 8 of its 19 tests go by the lens; 8 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/criteria/test_texts.py`: 1 of its 3 tests go by the lens; 1 guards no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/owner/merged_tasks.py`: a helper module that no kept test imports (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`)
- `tests/unit/owner/test_alone_rule.py`: 9 of its 10 tests go by the lens; 9 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/owner/test_autonomous.py`: the whole file: 4 of its 4 tests go by the lens; 4 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/owner/test_autonomous_asks.py`: 3 of its 6 tests go by the lens; 3 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/owner/test_away.py`: the whole file: 3 of its 3 tests go by the lens; 3 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/owner/test_breaker_options.py`: the whole file: 4 of its 4 tests go by the lens; 4 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/owner/test_criteria_note.py`: 4 of its 6 tests go by the lens; 4 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/owner/test_fewer_commands_texts.py`: the whole file: 10 of its 10 tests go by the lens; 10 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/owner/test_hold_place.py`: 4 of its 5 tests go by the lens; 4 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/owner/test_mac_read.py`: the whole file: 6 of its 6 tests go by the lens; 6 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/owner/test_old_words.py`: 6 of its 7 tests go by the lens; 6 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/owner/test_queued_turn.py`: the whole file: 1 of its 1 tests go by the lens; 1 guards no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/owner/test_texts.py`: 8 of its 10 tests go by the lens; 8 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/owner/test_waiting.py`: 29 of its 35 tests go by the lens; 29 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/owner/test_waiting_say.py`: the whole file: 9 of its 9 tests go by the lens; 9 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/owner/test_way.py`: 3 of its 4 tests go by the lens; 3 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/sessions/harness.py`: a helper module that no kept test imports (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`)
- `tests/unit/sessions/test_brainstorm_seat.py`: the whole file: 4 of its 4 tests go by the lens; 4 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/sessions/test_hook_rules.py`: 12 of its 19 tests go by the lens; 12 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/sessions/test_missed_act.py`: the whole file: 2 of its 2 tests go by the lens; 2 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/task/issues_world.py`: a helper module that no kept test imports (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`)
- `tests/unit/task/stops.py`: a helper module that no kept test imports (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`)
- `tests/unit/task/test_auto_open.py`: 8 of its 11 tests go by the lens; 8 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/task/test_autonomous_queue.py`: 12 of its 15 tests go by the lens; 12 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/task/test_explainers.py`: the whole file: 19 of its 19 tests go by the lens; 19 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/task/test_fact_question.py`: the whole file: 3 of its 3 tests go by the lens; 3 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/task/test_first_words.py`: the whole file: 3 of its 3 tests go by the lens; 3 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/task/test_forms.py`: 24 of its 25 tests go by the lens; 24 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/task/test_open.py`: 29 of its 38 tests go by the lens; 29 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/task/test_queue.py`: 18 of its 32 tests go by the lens; 18 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/task/test_read_stop.py`: the whole file: 5 of its 5 tests go by the lens; 5 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/task/test_stop_explainer.py`: the whole file: 9 of its 9 tests go by the lens; 9 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`
- `tests/unit/addons/flow/release_0426.py`: the readers of Lem 0.4.26, older than the release before, which only a removed test imported (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`)
- `tests/unit/addons/flow/said_world.py`: a helper module that no test imported on the base (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`)
- `tests/unit/addons/flow/test_corrections.py`: 15 of its 20 tests go by the lens; 13 guard no topic, no ruling and no record of the release before, 2 catch the same break as a kept test; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/addons/flow/test_corrections_turn.py`: 11 of its 14 tests go by the lens; 11 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/addons/flow/test_proposals_scan.py`: the whole file: 8 of its 8 tests go by the lens; 8 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/addons/flow/told.py`: a helper module that no test imported on the base (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`)
- `tests/unit/addons/outside/test_away_move.py`: 11 of its 13 tests go by the lens; 11 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/addons/outside/test_cast.py`: 8 of its 9 tests go by the lens; 8 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/addons/outside/test_experts.py`: 7 of its 10 tests go by the lens; 7 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/addons/outside/test_inbox_explainer.py`: the whole file: 9 of its 9 tests go by the lens; 9 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv` and `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/addons/outside/test_inbox_reads_first.py`: the whole file: 13 of its 13 tests go by the lens; 13 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/addons/outside/test_jev.py`: 5 of its 7 tests go by the lens; 5 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/addons/outside/test_review_stop_delivery.py`: 3 of its 5 tests go by the lens; 3 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/addons/outside/test_review_stop_message.py`: 6 of its 8 tests go by the lens; 6 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/addons/outside/test_stop_diff_message.py`: the whole file: 2 of its 2 tests go by the lens; 2 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/addons/outside/test_stop_explainer_message.py`: the whole file: 5 of its 5 tests go by the lens; 5 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/addons/outside/test_stop_reasons_message.py`: the whole file: 2 of its 2 tests go by the lens; 2 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/cli/test_tree.py`: 28 of its 29 tests go by the lens; 28 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/core/test_landing_own_cases.py`: 9 of its 11 tests go by the lens; 9 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/core/test_landing_stops.py`: 3 of its 5 tests go by the lens; 3 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/core/test_model_workers.py`: the whole file: 3 of its 3 tests go by the lens; 3 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/core/test_release_level.py`: the whole file: 1 of its 1 tests go by the lens; 1 guards no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/core/test_sentence_note.py`: the whole file: 8 of its 8 tests go by the lens; 8 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/core/test_sentence_note_landing.py`: the whole file: 3 of its 3 tests go by the lens; 3 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/settings/doctor/test_browser.py`: the whole file: 5 of its 5 tests go by the lens; 5 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/settings/doctor/test_command.py`: 4 of its 7 tests go by the lens; 4 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/settings/doctor/test_explainer.py`: 4 of its 5 tests go by the lens; 4 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/settings/doctor/test_tools.py`: 18 of its 27 tests go by the lens; 18 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/settings/test_init.py`: 6 of its 13 tests go by the lens; 6 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/settings/test_load.py`: 19 of its 33 tests go by the lens; 19 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/settings/test_own_explainer.py`: 6 of its 9 tests go by the lens; 6 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/settings/test_parked_tables.py`: 5 of its 7 tests go by the lens; 5 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/settings/test_set.py`: 10 of its 18 tests go by the lens; 9 guard no topic, no ruling and no record of the release before, 1 catches the same break as a kept test; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`
- `tests/unit/board/acts/__init__.py`: the package of the folder of the board's acts, which holds no case (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`)
- `tests/unit/board/acts/acts.py`: a helper module that no test imported on the base (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`)
- `tests/unit/board/acts/conftest.py`: the fixtures of the board's acts, which only the helper acts.py, dead on the base, read (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`)
- `tests/unit/board/duties/test_wakes.py`: 27 of its 31 tests go by the lens; 27 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`
- `tests/unit/board/pages/test_machine_silent.py`: the whole file: 8 of its 8 tests go by the lens; 8 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`
- `tests/unit/board/pages/test_queued_count.py`: the whole file: 5 of its 5 tests go by the lens; 5 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`
- `tests/unit/board/pages/test_queued_row_forms.py`: 1 of its 4 tests go by the lens; 1 guards no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`
- `tests/unit/board/service/refresh_marks.mjs`: a script that no test ran on the base (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`)
- `tests/unit/board/service/stream_holds.mjs`: a script that no test ran on the base (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`)
- `tests/unit/board/service/stream_visit.mjs`: a script that no test ran on the base (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`)
- `tests/unit/board/service/test_explainer_route.py`: 4 of its 5 tests go by the lens; 4 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`
- `tests/unit/board/views/test_backlog_view.py`: 15 of its 16 tests go by the lens; 15 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`
- `tests/unit/board/views/test_moved_ask_link.py`: 1 of its 2 tests go by the lens; 1 guards no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`
- `tests/unit/board/views/test_panel_explainers.py`: 5 of its 6 tests go by the lens; 5 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`
- `tests/unit/board/views/test_queue_failure.py`: the whole file: 1 of its 1 tests go by the lens; 1 guards no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`
- `tests/unit/board/views/test_queued_wait.py`: the whole file: 6 of its 6 tests go by the lens; 6 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`
- `tests/unit/board/views/test_review_stop_look.py`: the whole file: 2 of its 2 tests go by the lens; 2 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`
- `tests/unit/board/views/test_review_stop_words.py`: the whole file: 3 of its 3 tests go by the lens; 3 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`
- `tests/unit/board/views/test_sidebar_queued.py`: the whole file: 2 of its 2 tests go by the lens; 2 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`
- `tests/unit/board/views/test_time_card_bands.py`: the whole file: 1 of its 1 tests go by the lens; 1 guards no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`
- `tests/unit/board/views/timed.py`: a helper module that no test imported on the base (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`)
- `tests/unit/guides/speakers.mjs`: a script that only a removed case of test_home.py ran (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`)
- `tests/unit/guides/test_fewer_commands_docs.py`: the whole file: 7 of its 7 tests go by the lens; 7 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`
- `tests/unit/guides/test_guides.py`: the whole file, its last importers gone with the cut (task 7 removes it): 14 of its 14 tests go by the lens; 14 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`
- `tests/unit/guides/test_home.py`: 13 of its 15 tests go by the lens; 13 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`
- `tests/unit/guides/test_install.py`: every test of the file, which stays for the names other cases import: 3 of its 3 tests go by the lens; 3 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`
- `tests/unit/guides/test_rulings_held.py`: 15 of its 22 tests go by the lens; 15 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`
- `tests/unit/guides/test_wemake_limits.py`: the whole file: 2 of its 2 tests go by the lens; 2 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`
- `tests/unit/scan/test_scan_claim.py`: the whole file: 13 of its 13 tests go by the lens; 13 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`
- `tests/unit/scan/test_scan_findings.py`: 14 of its 16 tests go by the lens; 14 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`
- `tests/unit/scan/test_scan_job.py`: the whole file: 6 of its 6 tests go by the lens; 6 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`
- `tests/unit/scan/test_scan_report.py`: the whole file: 3 of its 3 tests go by the lens; 3 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`
- `tests/unit/scan/test_scan_tell.py`: the whole file: 8 of its 8 tests go by the lens; 8 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`
- `tests/unit/texts/test_retro_texts.py`: 7 of its 9 tests go by the lens; 7 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`
- `tests/unit/texts/test_scan_texts.py`: 10 of its 11 tests go by the lens; 10 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`
- `tests/unit/texts/test_word_counts.py`: 8 of its 9 tests go by the lens; 8 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`
- `tests/browser/today/marks.json`: data of the browser case `tests/browser/test_kept.py`, which went in task 3; no kept test or helper reads it now (task 7's sweep of the helpers) (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`)
- `tests/fakes/issues.py`: a stand-in of the issue tracker for `tests/unit/task/issues_world.py`, whose tests went in task 4; no kept test or helper reads it now (task 7's sweep of the helpers) (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`)
- `tests/fakes/served.py`: the board server of the journeys and browser cases of the server, which went in task 3; no kept test or helper reads it now (task 7's sweep of the helpers) (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`)
- `tests/fixtures/board/columns.py`: a fixture that no test imported on the base either; no kept test or helper reads it now (task 7's sweep of the helpers) (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`)
- `tests/fixtures/board/eight_steps.py`: a fixture that only `tests/fixtures/board/widest_rows.py` imported; no kept test or helper reads it now (task 7's sweep of the helpers) (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`)
- `tests/fixtures/board/frame.py`: a fixture of `tests/unit/board/views/test_backlog_view.py`, whose tests went in task 6; no kept test or helper reads it now (task 7's sweep of the helpers) (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`)
- `tests/fixtures/board/long_list.py`: a fixture of the browser case `tests/browser/test_room.py`, which went in task 3; no kept test or helper reads it now (task 7's sweep of the helpers) (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/levels.tsv`)
- `tests/fixtures/board/shelves.py`: a fixture of `tests/unit/board/views/test_backlog_view.py`, whose tests went in task 6; no kept test or helper reads it now (task 7's sweep of the helpers) (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`)
- `tests/fixtures/board/widest_rows.py`: a fixture that no test imported on the base either; no kept test or helper reads it now (task 7's sweep of the helpers) (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`)
- `tests/fixtures/experts/astra.md`: data of `tests/unit/addons/outside/test_experts.py`, whose tests went in task 5; no kept test or helper reads it now (task 7's sweep of the helpers) (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`)
- `tests/unit/addons/flow/runs.py`: a helper of `tests/unit/addons/flow/test_proposals_scan.py` and `told.py`, which went in task 5; no kept test or helper reads it now (task 7's sweep of the helpers) (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`)
- `tests/unit/addons/outside/breaker-20.md`: data of `tests/unit/addons/outside/test_inbox_reads_first.py`, whose tests went in task 5; no kept test or helper reads it now (task 7's sweep of the helpers) (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`)
- `tests/unit/board/pages/browser.js`: the browser script of the page cases that went in task 6; `eslint.config.mjs` no longer names it; no kept test or helper reads it now (task 7's sweep of the helpers) (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`)
- `tests/unit/board/pages/main-showcase.json`: data of the page cases that went in task 6; no kept test or helper reads it now (task 7's sweep of the helpers) (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`)
- `tests/unit/board/pages/palette.mjs`: a script of the page cases that went in task 6; no kept test or helper reads it now (task 7's sweep of the helpers) (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`)
- `tests/unit/board/pages/task-of-lem-0.4.6.json`: data of the page cases that went in task 6; no kept test or helper reads it now (task 7's sweep of the helpers) (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`)
- `tests/unit/guides/copy.mjs`: a script of `tests/unit/guides/test_home.py`, whose tests went in task 6; no kept test or helper reads it now (task 7's sweep of the helpers) (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-board-guides.tsv`)
- `tests/unit/owner/old/task-with-a-pick.json`: a record of an older release whose case went in task 4; the release before is 0.4.27, which `tests/histories` reads; no kept test or helper reads it now (task 7's sweep of the helpers) (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-task-owner.tsv`)
- `tests/browser/board_ui.py`: helper names that no kept test uses any more go; no test case goes (task 7's sweep of the helpers)
- `tests/browser/chromium.py`: helper names that no kept test uses any more go; no test case goes (task 7's sweep of the helpers)
- `tests/fixtures/board/panel.py`: helper names that no kept test uses any more go; no test case goes (task 7's sweep of the helpers)
- `tests/fixtures/board/waiting.py`: helper names that no kept test uses any more go; no test case goes (task 7's sweep of the helpers)
- `tests/hooks/claude_code.py`: helper names that no kept test uses any more go; no test case goes (task 7's sweep of the helpers)
- `tests/journeys/agent.py`: helper names that no kept test uses any more go; no test case goes (task 7's sweep of the helpers)
- `tests/unit/asks/world.py`: helper names that no kept test uses any more go; no test case goes (task 7's sweep of the helpers)
- `tests/unit/cli/reading.py`: helper names that no kept test uses any more go; no test case goes (task 7's sweep of the helpers)
- `tests/unit/core/scratch.py`: helper names that no kept test uses any more go; no test case goes (task 7's sweep of the helpers)
- `tests/unit/owner/alone_world.py`: helper names that no kept test uses any more go; no test case goes (task 7's sweep of the helpers)
- `tests/unit/task/spaces.py`: helper names that no kept test uses any more go; no test case goes (task 7's sweep of the helpers)
- `tests/unit/hooks/reach_world.py`: the keyword `started` of `bash` and `event`, which only the removed `test_criterion_3_the_sessions_own_agent_under_any_name_runs_his_word` of `tests/unit/hooks/test_reach.py` used, goes; no test case goes (decision 32)
- `tests/contract/test_team_settings_base.py`: 4 of its 12 tests go by the lens; 3 guard no topic, no ruling and no record of the release before, 1 catches the same break as a kept test; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
- `tests/hooks/test_fence_team_file.py`: 4 of its 8 tests go by the lens; 4 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
- `tests/unit/hooks/test_reach.py`: 1 of its 8 tests go by the lens; 1 guards no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
- `tests/unit/addons/outside/test_inbox_looks.py`: the whole file: 2 of its 2 tests go by the lens; 2 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
- `tests/unit/asks/test_answer_ends_the_page.py`: 2 of its 4 tests go by the lens; 2 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
- `tests/unit/asks/test_move_and_old_pages.py`: 2 of its 7 tests go by the lens; 1 guards no topic, no ruling and no record of the release before, 1 catches the same break as a kept test; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
- `tests/unit/asks/test_talk_page_in_inbox.py`: 4 of its 9 tests go by the lens; 3 guard no topic, no ruling and no record of the release before, 1 catches the same break as a kept test; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
- `tests/unit/asks/test_thread_page.py`: 11 of its 13 tests go by the lens; 9 guard no topic, no ruling and no record of the release before, 2 catch the same break as a kept test; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
- `tests/unit/board/test_look.py`: the whole file: 1 of its 1 tests go by the lens; 1 guards no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
- `tests/unit/cli/test_uninstall_owner_files.py`: 7 of its 14 tests go by the lens; 7 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
- `tests/unit/criteria/test_persona_votes.py`: 1 of its 2 tests go by the lens; 1 guards no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
- `tests/unit/kernel/test_whole_write_links.py`: 3 of its 5 tests go by the lens; 3 catch the same break as a kept test; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
- `tests/unit/landing/test_body_size.py`: 6 of its 7 tests go by the lens; 5 guard no topic, no ruling and no record of the release before, 1 catches the same break as a kept test; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
- `tests/unit/landing/test_explainer_held.py`: the whole file: 1 of its 1 tests go by the lens; 1 guards no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
- `tests/unit/landing/test_failed_proof_run.py`: 1 of its 4 tests go by the lens; 1 guards no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
- `tests/unit/landing/test_front_wait.py`: 3 of its 4 tests go by the lens; 3 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
- `tests/unit/landing/test_later_run_read.py`: 3 of its 11 tests go by the lens; 3 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
- `tests/unit/landing/test_trim_lines.py`: 1 of its 2 tests go by the lens; 1 guards no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
- `tests/unit/settings/doctor/test_inbox_address.py`: the whole file: 2 of its 2 tests go by the lens; 2 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
- `tests/unit/settings/test_settings_links.py`: 5 of its 11 tests go by the lens; 5 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
- `tests/unit/task/test_taken_branch.py`: 2 of its 6 tests go by the lens; 2 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
- `tests/unit/task/test_unread_record.py`: 2 of its 12 tests go by the lens; 1 guards no topic, no ruling and no record of the release before, 1 catches the same break as a kept test; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
- `tests/unit/core/test_hooks_imports.py`: 1 of its 3 tests go by the lens; 1 guards no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
- `tests/contract/test_main_build.py`: 2 of its 3 tests go by the lens; 2 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
- `tests/unit/cli/test_launch.py`: 4 of its 6 tests go by the lens; 4 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
- `tests/unit/cli/test_version_guard_on_main.py`: 1 of its 3 tests go by the lens; 1 guards no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
- `tests/unit/main_build/test_old_builds.py`: the whole file: 1 of its 1 tests go by the lens; 1 guards no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
- `tests/unit/landing/export_notes.py`: a helper module that no kept test imports; its one importer, `tests/unit/addons/outside/test_inbox_reads_first.py`, went in task 5 (`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/unit-settings-addons.tsv`; review 2, must-fix 4)
- `tests/contract/test_probes.py`: 3 of its 5 tests go by the lens; 3 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
- `tests/unit/sessions/test_hand_over_probe.py`: the whole file: 2 of its 2 tests go by the lens; 2 guard no topic, no ruling and no record of the release before; each test's reason is its line in `docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/record/added-on-the-base.tsv`
