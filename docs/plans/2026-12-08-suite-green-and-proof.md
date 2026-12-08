# The new suite, area 1: the tests of the green verdict and of the proof of the criteria

careful: yes, because the change writes the tests that guard two of the owner's topics ("The landing lets through a change that should not land: one the checks or the review did not pass ..." and "A criterion's test is taken as its proof when it is not ..."), deletes the old tests of that area, and moves two guards of `docs/rulings/history.md` (the lowered bar) to new tests: a new test that cannot fail, or a moved guard that holds less, lowers the bar of every later landing.

## Acceptance criteria

Size: full, because it writes the tests of thirteen areas and the browser set of the merged list (`.claude/reviews/2026-12-08/minimal-suite/merged-list.md` of the main checkout), in fourteen parts.

1. Each rule of the green verdict has a test that fails when the rule breaks: a task whose unit check failed never reads green, and the test goes red when the verdict skips the checks.
   - no test: the change is the tests themselves, and the base commit already holds the rules they test, so each new test passes on the base too and `lem criteria red` cannot show it; each builder shows instead that each new test fails when its rule breaks (a one-line break of the rule in the code, the test's run, the code put back), with each command and the exact last line of its output in its report

## How it works

Each row of the list is one rule. A row becomes a case of a table test, or a test of its own, at
the level the list names; a row "input X011" or "input X013" is one more case of its row's table.

```mermaid
flowchart TD
  A["A row of the list"] --> B{"Its One test key"}
  B -->|"green, checks-hold, proof or proof-verdict"| C["One case of that table test"]
  B -->|"a dash"| D["A test of its own"]
  C --> E["The builder breaks the rule in the code for a moment"]
  D --> E
  E --> F{"Does the test go red?"}
  F -->|"no"| G["The test cannot fail: it is rewritten"]
  F -->|"yes"| H["The code is put back, and the old tests the new test holds go"]
```

## How it holds the load

The approval's load: about 159 new test functions for the whole feature, and the six fast
levels of a landing may take 1 to 2 minutes more than on main today (the list's unmeasured
estimates). This part writes about 19 of the 159 functions (the list's part 6 method: one table
test per key, one test per row with a dash): 4 tables and 15 tests of their own. All but three
are unit tests that call a function of `src/lem/model/landing/` or `src/lem/app/landing/` with
facts and start no process and no git, so they add a fraction of a second each (unmeasured
estimate). The three contract tests (C010, C022, X014) each make one throwaway repository with
real git, a few seconds each (unmeasured estimate). The old unit tests that go (task 6) take
time out of the unit level. Each builder gives the time of the unit level of its files, as the
test entry prints it; the full run of the feature's last criterion measures the whole.

## Tasks

The rows are those of the merged list, part 2 ("1 Green and proof", C001 to C026) and part 3
(X011, X013, X014). A builder reads its rows there, and an old test at 2b0b24b0c
(`git show 2b0b24b0c:PATH`) where the row's rule is not plain from the code. The fixtures of
`tests/unit/landing/proposals.py`, `tests/unit/landing/worlds.py`, `tests/fakes/` and
`tests/model/landings.py` stay and may be used.

The rules of every task:

- A test asserts the result's keys (a reason's key, a refusal's code, a step's name, a flag),
  never the words of a sentence: no test of a sentence, a layout detail or a version number.
- Each new case is shown to fail: the builder breaks the case's rule in the code with the
  smallest edit (a condition turned, a reason left out, a check skipped), runs the test, sees it
  red, and puts the code back with `git -C WORKTREE checkout -- FILE`. The report lists each
  case with the file and edit that broke it and the exact last line of the red run. A case that
  stays green under the break is rewritten, never kept.
- No fixed wait, no clock: a test that waits for a process polls for the value.
- An old test goes when the new tests hold each of its assertions but sentences; the report
  names it and the row that holds each assertion. An old test with an assertion of another area
  (the merge, filing, Jev, conflicts, the serial lock, the polish pass, a record of the release
  before) stays whole. The model and histories levels stay whole. The guards of
  `docs/rulings/history.md` go only as task 1 says.
- Each builder runs the unit or contract level of the files it changes, never the whole suite.

1. **The green table.** One table test `green` over `src/lem/model/landing/green.py::found`
   (through `green.reasons` or the keys of its reasons) with one case for each input of the rows
   C001 (a record that meets each condition gives no reason), X011 (two unanswered persona
   reads), C002 (a missing, red, refused or stopped check: one case each), C003 (the branch's own
   checks), C004 (a lowered bar not held, not judged, held, and one held beside one not held, on
   both tracks), C006 (a must-fix, no answered review, two silent runs), C008 (a careful task on
   the fast track, and on the standard track; an edit of `.lem/settings.toml` made careful by
   `src/lem/model/landing/careful.py::reasons`), C024 (a changed criterion with no later approval;
   his Yes, a later approval and a change back each clear it), C025 (no approval; an approval by
   `alone`, also a night's) and C026 (a pick of the dialectic, an unsettled pick of the lead, one
   expert under each `branch.one_lab`; the personas', the gate's and his own give none). It moves
   the two guards of the lowered bar: in the same commit that deletes
   `tests/unit/landing/test_green.py::test_a_lowered_bar_is_not_green_unless_the_review_holds_its_reason`
   and `tests/unit/landing/test_bar.py::test_a_lowered_bar_the_review_does_not_hold_is_a_reason_on_both_tracks`,
   the line of `docs/rulings/history.md` names the new test in their place. The new cases hold
   each case of the two guards by key: on both tracks, a bar held gives no reason, a bar not
   held gives one bar reason, an unjudged bar gives one, an empty list gives none, a list of one
   held and one not gives exactly one, red checks with no bar give only the checks' reason, and
   the branch's own checks beside a bar not held give those two reasons in that order. Then the
   old tests of `tests/unit/landing/test_green.py` and `tests/unit/landing/test_bar.py` that the
   table holds go.
   Serves criterion 1. Files: `tests/unit/green/test_green.py` (new), `docs/rulings/history.md`,
   `tests/unit/landing/test_green.py`, `tests/unit/landing/test_bar.py`.
2. **The review and the pull request.** Tests of their own for C005 (a review form with no bar
   list, or fewer must-fix than bars not held, is refused: `review.decide` with
   `src/lem/model/landing/review_form.py::bar_refused`), C007 (a review of an older tip covers no
   new tip, unless git showed a carry: `src/lem/model/landing/review_cover.py::covers` and
   `src/lem/model/landing/carry.py::source`, with the clean merge as a fact), C013 (green exactly
   when the reason list is empty, also for a reason with no text:
   `src/lem/model/landing/propose.py::made`), C014 (the pull request's head and body show the
   verdict, each reason's key, the proof and each decision with its actor:
   `src/lem/app/landing/pr_text.py::body`, read by keys and ids) and C015 (a criterion with no
   red-on-base and green-on-tip run is not green, and the pull request's "proved" of
   `src/lem/app/landing/pr_criteria.py::proved` agrees with the verdict). The old tests of
   `tests/unit/landing/test_review.py` and `tests/unit/landing/test_carry.py` that these hold go.
   Serves criterion 1. Files: `tests/unit/green/test_review.py` (new),
   `tests/unit/landing/test_review.py`, `tests/unit/landing/test_carry.py`.
3. **The checks that hold, and the order of the steps.** One table test `checks-hold` over
   `src/lem/model/landing/checks.py::holds` and `checks.moved` for C009 (a new tip, changed
   inputs or check commands, a stopped run, a moved base: one case each) and C018 (the criteria
   or the test inputs changed while a proof or a check ran); tests of their own for C011 (a
   killed check or a nonzero exit does not pass: `src/lem/app/landing/checks_output.py::ended`
   on `/bin/sh -c "kill -9 $$"` and `checks_run.outcome_of`), C012 (`propose` is never due while
   the checks are due: `src/lem/model/landing/phases.py::due`; and a step not due makes no act:
   `src/lem/app/landing/step.py::allowed` refuses with `not-due`) and C023 (a plan at the tip
   whose criteria are not the approved ones is refused at the checks:
   `src/lem/model/criteria/plan.py::against`, and `src/lem/app/landing/checks_plan.py::verified`
   on a throwaway repository in `tmp_path`).
   Serves criterion 1. Files: `tests/unit/green/test_checks.py` (new),
   `tests/unit/landing/test_review.py`.
4. **The proof.** One table test `proof` for C016 (a test that passes on the base, fails on
   the branch, cannot start on the base with 126 or 127, or passes on the base by a carried
   file: `src/lem/model/landing/checks_red.py::problem_of` and `overlaid`) with the input X013 (a
   missing exit on the base is not red: `src/lem/app/landing/checks_judge.py::criteria_of`), and
   C017 (no run without a test and its reason, with an uncommitted input, or with the base equal
   to the tip: `checks_red.precondition`); one table test `proof-verdict` over
   `src/lem/model/landing/green_proof.py` for C019 (one verdict for each criterion, also when two
   criteria share a command), C020 (a missing, duplicate or unknown verdict is refused:
   `green_proof.refused`) and C021 (a changed test file, base exit or kept branch output expires
   the verdict; changed words of the output do not: `green_proof.evidence`).
   Serves criterion 1. Files: `tests/unit/green/test_proof.py` (new),
   `tests/unit/landing/test_review.py`.
5. **The contract cases, with real git.** Tests of their own at the contract level, each in a
   throwaway repository (`tests/fakes/repo.py::RealRepo`, bound to Lem's git adapter as
   `git_cli.bind(Place(checkout, home, environ=git_env()))`): C010 (a check command that changes
   a tracked file or moves HEAD earns no pass, and the checks remove the untracked files their
   commands leave: `src/lem/app/landing/checks_judge.py::tree_refusal` and
   `src/lem/app/landing/checks_tree.py::swept`), C022 (the two-worktree proof run maps the exits,
   lays only the test files over the base, and removes its own worktrees:
   `src/lem/app/landing/checks_criteria.py::red` with `checks_red_places`), and X014 (a commit
   of backlog items only carries the checks, a code commit does not:
   `src/lem/app/landing/item_carry.py::chain` and `checks.holds`). The journey guard
   `tests/journeys/landing/test_checks.py::test_the_checks_remove_what_their_commands_leave`
   stays.
   Serves criterion 1. Files: `tests/contract/test_landing_git.py` (new).
6. **The old tests of the area that are left.** Read each test of the kept files of the area
   (`tests/unit/landing/test_green.py`, `test_bar.py`, `test_review.py`, `test_carry.py`,
   `tests/journeys/landing/test_checks.py`, `tests/journeys/landing/test_review.py`) against the
   new tests of tasks 1 to 5, by the rule above: delete each one the new tests hold whole, and a
   file that holds no test any more. The two journey guards of `docs/rulings/history.md`
   (`test_an_edit_of_lem_s_own_settings_gets_the_full_set_whatever_the_shape_says`,
   `test_the_checks_remove_what_their_commands_leave`) stay. A helper module no test imports
   any more goes too.
   Serves criterion 1. Files: the six named, and the helpers of `tests/unit/landing/` that they
   leave unused.

## Decisions

- The criterion takes `- no test:` and a break of each rule in the builders' reports, not test
  lines. `lem criteria red` refuses a test that passes on the base commit
  (`src/lem/model/landing/checks_red.py`, `PASSED`), and every new test passes there, since the
  base already holds the rules: no test line can hold this criterion. The break shows the one
  thing the line would: that the test fails when the rule is not there.
- The two unit guards of the lowered bar move to the green table, and their new cases hold
  each of their cases by key, not by the words of the reasons. The ruling is about whether the
  request is green (`docs/rulings/history.md`, "A lowered bar ..."), and the feature's ask
  forbids a test of a sentence. The words they asserted are not held after this part.
- The two journey guards (the settings edit and the checks' sweep) stay where they are. Their
  rows (C008, C010) get new tests at the unit and contract level, which run in every landing,
  and the journeys also hold the whole path (the CLI, the floor of the brief, the next step),
  which a unit test does not.
- The model and histories levels stay whole: the owner's word of 2026-12-08 keeps them
  (`57b1fc8cc`, "the model and histories levels"), and `tests/model/test_green.py` holds C013
  in part; task 2 writes C013 at unit level beside it, with the reason with no text that it
  leaves out.
- The new unit tests go into a folder of their own, `tests/unit/green/`, so that the later parts
  find the area by its name, and the old `tests/unit/landing/` files shrink as their tests go.

## What it will not verify

- That the words of a reason, a refusal or the pull request read well: no test reads a
  sentence, by the feature's rule. The review reads the words.
- The time of the fast levels on main before and after: each builder gives the time of its own
  files only; the feature's last criterion measures the whole run.
- A rule of the list that this area names "no test" (part 6, "What the list leaves without a
  test", topics 1 and 8: a killed rerun, X001) stays without one.

## The bar

- `tests/unit/landing/test_green.py`: its tests of the green verdict go; the green table of task 1 holds each by key, and the guard's line of `docs/rulings/history.md` names the new test.
- `tests/unit/landing/test_bar.py`: its tests of the lowered bar go; the green table of task 1 holds each by key, and the guard's line names the new test.
- `tests/unit/landing/test_review.py`: its tests of rows C005 to C021 go; tasks 2 to 4 hold each.
- `tests/unit/landing/test_carry.py`: its tests of row C007 go; task 2 holds each.
- `tests/journeys/landing/test_checks.py` and `tests/journeys/landing/test_review.py`: a test goes only when tasks 1 to 5 hold each of its assertions; the guards stay.
