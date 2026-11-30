# A criterion's test line holds only tests

careful: yes, because the topic "A criterion's test is taken as its proof when it is not: it passes on the base commit too" is in reach: tasks 1 and 2 change what a test line may name, which the red check lays over the base commit.

## Acceptance criteria

Size: full, because the refusal reaches two commands, the builder's instructions and the red check's fix text, and it touches what a criterion's test may name.

1. `lem criteria record` refuses a test line that names a file the branch changed and whose path is not a test's path, and the refusal names that file and says to remove it from the line. A test's path is the rule the bar already uses: a folder `tests`, `test`, `spec`, `specs` or `__tests__`, or a name `test_*`, `*_test.EXT`, `*.test.EXT` or `*.spec.EXT`.
   1. The branch of criteria-wait-line-says-it-waits changed `src/lem/model/task/first_steps.py` and `tests/unit/task/test_queue.py`.
   2. Its builder records the test line `... in tests/unit/task/test_queue.py src/lem/model/task/first_steps.py`.
   3. `lem criteria record` refuses it, names `src/lem/model/task/first_steps.py`, and says to remove it from the line.
   4. The builder records the line with `tests/unit/task/test_queue.py` alone, and it is recorded.
2. A named file goes through when its path is a test's path, or when the branch did not change it: a line with `tests/unit/task/test_queue.py`, `tests/fixtures/orders.json`, `pkg/order_test.go` and an unchanged `testdata/orders.json` is recorded as today.
3. The landing's checks refuse the same line before their first check command and before their wait for the machine's load, with the same file named: a plan whose test line got `src/lem/model/task/first_steps.py` after its record makes `lem land checks` stop at once, and no check command runs.
4. A changed source file that holds its own unit test is refused too, and the fix says to put the test in a test file, since the file laid over the base commit would carry the change: a branch that changed `src/lib.rs` with a `#[cfg(test)]` module and names `src/lib.rs` on its test line is refused.
5. No instruction of Lem tells a builder to name every file the test needs: the fast track's builder brief, the build stage and the fix text of the refusal "passes on the base commit too" say to name the test files and the test helpers only, never a source file the branch changed.

## How it works

Each file named on a criterion's test line goes through one rule, at `lem criteria record` and at the start of `lem land checks`. The rule reads the path and whether the branch changed the file.

```mermaid
flowchart TD
  A["A file is named on a test line"] --> B{"Did the branch change it?"}
  B -->|"no"| OK["It goes through"]
  B -->|"yes"| C{"Is its path a test's path?"}
  C -->|"yes"| OK
  C -->|"no"| D{"Does its language keep unit tests in the source file?"}
  D -->|"no"| R["Refused: remove the file from the line"]
  D -->|"yes"| S["Refused: remove the file; a test in it goes into a test file"]
```

## Tasks

1. **The rule, and its refusal at `lem criteria record`.** Serves criteria 1, 2 and 4. One pure function in `src/lem/model/landing/checks_red.py` takes the criteria and the set of files the branch changed, and gives a `Refusal` or `None`. It reads each named file in its normal form first, as git reads the name: `posixpath.normpath` of it, so that a `./` before it and each `..` in it are gone (`lines.tested` keeps the name as written, and `checks_red_places.laid` lets git resolve it, so `./src/lem/model/task/first_steps.py` and `./tests/../src/lem/model/task/first_steps.py` lay the same file as `src/lem/model/task/first_steps.py`). It refuses the first named file whose normal form the branch changed and does not match `TEST_FILE` of `src/lem/model/landing/bar_lines.py`. The refusal names the criterion and the file as the line writes it. The record keeps the name as written. Its fix says to remove the file from the test line and to name only test files and test helpers there. For a file whose suffix is in `INLINE_TESTS` (`.rs`), the fix says the same and one sentence more: when the test is in that file, move it into a test file, since the file laid over the base commit carries the change. The suffix says only that the language may keep a test in the file, not that this test is there, so the fix holds both cases: a line `tests/export.rs` with a changed `src/lib.rs` that holds only the implementation is told to remove `src/lib.rs`, and a `src/lib.rs` with its own `#[cfg(test)]` module is told where its test goes. `lem criteria record` (`recorded` in `src/lem/app/criteria/show.py`) calls it before it writes the record, with the files the branch changed as git gives them in the worktree (decision 1). `lem criteria show` and `lem criteria approve` do not call it (decision 2). Files: `src/lem/model/landing/checks_red.py`, `src/lem/app/criteria/show.py`, a git helper of `src/lem/app/landing/checks_git.py` or `src/lem/app/criteria/` if one is needed, unit cases in `tests/unit/landing/test_checks_red.py` for the rule (the case of criterion 1, the same file written `./src/lem/model/task/first_steps.py` and `./tests/../src/lem/model/task/first_steps.py`, each path of criterion 2, `src/lib.rs` of criterion 4, and `tests/export.rs` with a changed `src/lib.rs`, whose fix says to remove it), and one case of `lem criteria record` in a throwaway repository, at the level where the existing cases of `record` live.
2. **The refusal before the landing's first check command.** Serves criterion 3. `checked` in `src/lem/app/landing/checks_criteria.py`, which `ready` of `src/lem/app/landing/checks_ready.py` calls before the first command and before the load gate, also calls the rule of task 1. It gives the rule the files of `git diff --name-only BASE TIP` (the `changed` list that `prepared` already reads) and the test lines as they stand at the tip: from the plan at the tip when the task has a plan and that plan reads, else from the record (decision 4). So a line edited after its record is refused with its file named, before `checks_plan.verified` would refuse it only as a digest that does not match. `lem criteria red` goes through `checked` too, and refuses the same line. Files: `src/lem/app/landing/checks_criteria.py`, perhaps `src/lem/app/landing/checks_plan.py` for a reader of the plan at the tip, and `tests/journeys/landing/test_checks.py` with the case of criterion 3. In that module three journeys commit `check.sh` at the root and name it on the test line, and the rule refuses them before the step each one tests: `test_a_pass_after_which_the_criteria_do_not_hold_is_refused` (the polish), `test_a_criterion_that_changed_while_the_checks_waited_takes_no_proof_of_the_old_one` (the load gate) and `test_a_stop_during_the_criteria_tests_keeps_the_run_stopped` (the script). Each moves its script to `tests/check.sh`, in its commit, its command and its file, and tests what it tested. The builder runs the unit level and the journeys of `tests/journeys/landing/` and moves any other fixture that names a file the branch changed outside a test folder the same way; a case is never changed to expect the new refusal unless the refusal is what it tests.
3. **The words that sent builders to name every file the test needs.** Serves criterion 5. `skills/lem/prompts/small.md` step 8, `skills/lem/stages/build.md` (the part on `lem criteria red`, near "name every file the test needs" and the `run_without` sentence), rule 3 of `agents/lem-builder.md` ("each file it needs"), and the texts of `problem_of` in `src/lem/model/landing/checks_red.py`: "passes on the base commit too" gets the fix to name only the test files and the test helpers, never a source file the branch changed, and "does not start on the base commit" says the same of a helper. Its unit cases in `tests/unit/landing/test_checks_red.py` follow the new texts. This task is the documentation task as well: no page of `docs/` describes the test line's files (searched for "base commit", "laid", "test line" and "run_without" in `docs/*.md`).

## Decisions

1. **"The branch changed it" at `lem criteria record` is read from the worktree as it is**: the files that differ between the merge-base with the task's base and the worktree, committed or not, and the files git does not track yet and does not ignore. A builder may run `record` before it commits, and an edit of a source file that is not committed is the same defect. The landing reads `BASE..TIP` only, since its precondition already refuses a worktree with changes nobody committed.
2. **The refusal lives in `record` and in the landing's checks, not in `sheet_of`.** `sheet_of` reads text and has no git facts; with the rule there, `show`, `approve`, the board and the landing's `verified` would need the branch's diff, and a criterion on record would stop being readable. `record` is the builder's step, and the landing's check is the last point before a check run is spent.
3. **The rule is one function in the model, with the bar's own `TEST_FILE` and `INLINE_TESTS`**, which the owner named in the interview ("y" to the bar's existing rule, `directions.md`). No setting and no new list of paths.
4. **The landing reads the test lines at the tip.** A line edited after `record` is the case of criterion 3, and the record's criteria do not hold it. When the plan at the tip does not read, the rule takes the record's criteria, and `checks_plan.verified` refuses later as it does today.

## Not verified

- A project whose test helpers sit outside a test folder and that the branch changes (a changed `testdata/orders.json`) is refused. The owner chose this rule in the interview; no task here measures how often it happens in other projects.
- Python doctests and other tests inside a source file of a language not in `INLINE_TESTS` get the general fix text, not the inline one.
