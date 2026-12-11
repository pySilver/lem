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
estimates). This part writes about 21 of the 159 functions (the list's part 6 method: one table
test per key, one test per row with a dash): 4 tables and about 17 tests of their own. All but
four are unit tests that call a function of `src/lem/model/landing/` or `src/lem/app/landing/`
with facts and start no process and no git, so they add a fraction of a second each (unmeasured
estimate). The contract tests (C010, the git read of C023, X014) each make one throwaway
repository with real git and run in every landing, a few seconds each (unmeasured estimate).
C022, the two-worktree proof run, is a journey: its row says `night`, and the journeys level runs
whole in the full level, each night and before a release; a landing runs only the journey case
files its diff changes or adds (`tests/levels.py`, `chosen`), so this task's landing runs
`tests/journeys/landing/test_proof_run.py`, 4.87 s alone (task 5's report). The old unit tests
that go (task 6) take time out of the unit level. Each builder gives the time of the level of its
files, as the test entry prints it; the full run of the feature's last criterion measures the
whole.

## Tasks

The rows are those of the merged list, part 2 ("1 Green and proof", C001 to C026) and part 3
(X011, X013, X014). A builder reads its rows there, and an old test at 2b0b24b0c
(`git show 2b0b24b0c:PATH`) where the row's rule is not plain from the code. The fixtures of
`tests/unit/landing/proposals.py`, `tests/unit/landing/worlds.py`, `tests/fakes/` and
`tests/model/landings.py` stay and may be used.

The rules of every task:

- A test asserts the result's keys (a reason's key, a refusal's code, a step's name, a flag),
  never the words of a sentence: no test of a sentence, a layout detail or a version number. A
  test that must find a text of the record in an output takes that text from the record or from
  the module's own function or constant, never from a literal it writes.
- A rule is tested where it acts, not only in its helper: when a caller decides with a helper
  (a refusal it raises, a step it refuses, a pass it records), the case goes through that
  caller, so that a caller that drops the helper's call goes red too.
- Each new case is shown to fail: the builder breaks the case's rule in the code with the
  smallest edit (a condition turned, a reason left out, a check skipped), runs that one case by
  its node id (`.venv/bin/python -I -B tests --level LEVEL FILE::TEST[CASE]`), sees it red, and
  puts the code back with `git -C WORKTREE checkout -- FILE`. The report lists each case with
  its node id, the file and edit that broke it, the exact last line of the red run (`collected
  1, ... failed 1`), and the line of pytest's output that names the failed assertion of that
  case. A failure in setup, in collection or in another case is no red: the builder finds the
  break that reaches the case's own assertion. A case that stays green under the break is
  rewritten, never kept. Each case of a table test has an id, so that its node id names it.
- The tasks run one after the other, never two at one moment: each builder breaks files of
  `src/` for a moment, and a second builder in the same worktree would run its tests on that
  break, or put it back while the first one's test runs.
- No fixed wait, no clock: a test that waits for a process polls for the value.
- An old test goes when the new tests hold each of its assertions but sentences; the report
  names it and the row that holds each assertion. An old test with an assertion of another area
  (the merge, filing, Jev, conflicts, the serial lock, the polish pass, a record of the release
  before) stays whole. The model and histories levels stay whole. The guards of
  `docs/rulings/history.md` go only as task 1 says.
- Each builder runs the level of the files it changes, never the whole suite.

1. **The green table.** One table test `green` over `src/lem/model/landing/green.py::found`
   (the keys of its reasons: kind and subject) with one case for each input of the rows
   C001 (a record that meets each condition gives no reason), X011 (one unanswered persona read
   gives no reason; two in a row give `unread`), C002 (a missing, red, refused or stopped
   check: one case each), C003 (the branch's own checks), C004 (below), C006 (a must-fix, no
   answered review, two silent runs), C008 (a careful task on the fast track gives `fast`, and on
   the standard track none; an edit of `.lem/settings.toml` made careful by
   `src/lem/model/landing/careful.py::reasons`), C024 (a changed criterion with no later approval;
   his Yes, a later approval and a change back each clear it), C025 (no approval; an approval by
   `alone`, also a night's) and C026 (a pick of the dialectic, an unsettled pick of the lead, one
   expert under each `branch.one_lab`; the personas', the gate's and his own give none).
   C004 has these inputs, each on both tracks, with the keys it asserts: a listed bar held
   (`holds=True`) gives no reason; a listed bar not held (`holds=False`) gives one `lowered`
   whose subject is the bar's file; a listed bar with no verdict (`holds=None`) gives one
   `lowered` whose subject is the bar's file; a review with no bar list (`bar_listed=False`)
   gives one `lowered` with no subject; an empty list gives none; a list of one held and one not
   gives exactly one `lowered`, of the one not held; red checks with no bar give only
   `not-passed`; and the branch's own checks beside a bar not held give `own-checks` then
   `lowered`, in that order. These cases hold each case of the two guards of the lowered bar,
   which move here: in the same commit that deletes
   `tests/unit/landing/test_green.py::test_a_lowered_bar_is_not_green_unless_the_review_holds_its_reason`
   and `tests/unit/landing/test_bar.py::test_a_lowered_bar_the_review_does_not_hold_is_a_reason_on_both_tracks`,
   the line of `docs/rulings/history.md` names the new test in their place. Then the old tests of
   `tests/unit/landing/test_green.py` and `tests/unit/landing/test_bar.py` that the table holds
   go.
   Serves criterion 1. Files: `tests/unit/landing/green/test_green.py` (new),
   `docs/rulings/history.md`, `tests/unit/landing/test_green.py`, `tests/unit/landing/test_bar.py`.
2. **The review and the pull request.** Tests of their own for:
   - C005: a review form with no bar list, or fewer must-fix than bars not held, is refused
     through `src/lem/model/landing/review.py::decide` (the code of
     `src/lem/model/landing/review_form.py::bar_refused`).
   - C007: a review of an older tip covers no new tip, unless git showed a carry. The carry is
     tested where it is made: `src/lem/model/landing/base.py::judged` with an `After` whose
     merge of the reviewed tip is the new tip's tree gives `carried=True` and the reviewed tip;
     one whose merge is another tree, or a clash, gives `carried=False`. Each `Based` it gives
     then goes through `src/lem/model/landing/review_cover.py::covers` (with
     `src/lem/model/landing/carry.py::source`): the first covers the new tip, the others do
     not.
   - C008, the review's floor: a standard-track record with an edit of `.lem/settings.toml`
     (careful by `careful.reasons`) refuses a review of kind `read` with `under-floor` and takes
     one of kind `full` with `floor == "full"`, both through `review.decide`.
   - C013: `src/lem/model/landing/propose.py::made` gives `green` exactly when its
     `reason_keys` are empty, on the inputs `green.found` makes: none; one reason with words;
     and a must-fix beside a stale review, where the must-fix's reason has no words
     (`green_review.fixes` leaves them to the coverage's reason): not green, with both keys in
     `reason_keys`. No producer in `src/lem/model/landing/` makes a reason with no words alone
     (`green.unread`, `green_review.fixes` and `green_review.keyed` give words to the first),
     so no case builds one alone.
   - C014: the pull request's text agrees with the proposal's record.
     `src/lem/app/landing/pr_text.py::body` holds `pr_head.GREEN` exactly when the proposal is
     green; else each text of `Proposed.reasons` as a line of its head; and the line that
     `src/lem/app/landing/pr_decisions.py::line_of` gives for each `Taken` decision of the
     record, once. `Proposed.reason_keys` holds the key of each reason of `green.found`. Each
     expected line comes from the record through these functions and constants, so the test
     writes no sentence; a decision's id and a reason's key are read from the record, where they
     are, and not from the body, which shows neither. Beside these, by the record's own values
     (the ladder's pick on question 4 of the plan talk): for each criterion with tests, the body
     holds each test's command beside `pr_criteria.PROVED` when `pr_criteria.proved` is true, and
     beside "not checked" when it is false; and the body's line of each `Taken` decision holds the
     decision's `what`, its `chose` and its actor as `pr_decisions.who(decision)` gives it. So a
     `criterion_lines` that drops the proof lines, and a `line_of` that drops the actor, go red.
   - C015: `green_checks.shown` (through `green.found`) and
     `src/lem/app/landing/pr_criteria.py::proved` agree on the records a run of the checks
     writes: a criterion whose run is red on the base and green on the tip gives no `untested`
     and `proved` is true; a criterion with tests and no such run gives `untested`, and `proved`
     is false; a record whose criteria digest is not the run's makes `proved` false and the
     checks due (`checks.holds`). A record with outcome `passed` and a test that is not red on
     the base is not built: such a test has a problem (`checks_red.problem_of`), its run is not
     `ok`, and the checks are refused (`checks_judge.criteria_refusal`), so the record has
     outcome `refused`, which gives `not-passed`, and `proved` is false.
   The old tests of `tests/unit/landing/test_review.py` and `tests/unit/landing/test_carry.py`
   that these hold go.
   Serves criterion 1. Files: `tests/unit/landing/green/test_review.py` (new),
   `tests/unit/landing/test_review.py`, `tests/unit/landing/test_carry.py`.
3. **The checks that hold, and the order of the steps.** One table test `checks-hold` over
   `src/lem/model/landing/checks.py::holds` for C009 (a new tip, changed inputs or check
   commands, a stopped run: one case each; and one move of origin's base with two cases: in
   `preparing` with no strict rule the run still holds, and with a strict rule of
   `src/lem/model/landing/moved_base.py::strict`, a conflicting start, the checks are due) and
   C018 (the criteria changed while a check ran: `checks.moved`). Tests of their own for:
   - C018 where it acts: `src/lem/app/landing/checks_criteria.py::with_red` refuses to write a
     run whose criteria changed while it ran (`ran` with other criteria than the record now), and
     writes it when they did not; `src/lem/app/landing/checks_plan.py::can_take` takes no kept
     run whose inputs (`Red.inputs`) are not the live ones, or whose digest is not the
     criteria's, and takes it when both match. Both with a task that has no plan path, so
     `checks_plan.verified` reads no git. And one case of `checks_verdict.Judgment.judged` (the
     ladder's pick on question 6 of the plan talk): a record that holds an earlier proof the
     checks may take (`early` taken), the criteria changed in the stored record after the run
     began, and the ports and the proof runner replaced by fakes; it asserts the refusal
     `contract-moved`, the outcome `refused`, that the earlier proof is not taken, and that the
     proof runner was not called. A `judged` that skips `reread` goes red here, and only here:
     with no earlier proof the proof runs again and `with_red` refuses it with the same code,
     which is why the kept journey cannot show the skip.
   - C011: a killed check or a nonzero exit does not pass:
     `src/lem/app/landing/checks_output.py::ended` on `/bin/sh -c "kill -9 $$"` and
     `checks_run.outcome_of`.
   - C012: `propose` makes no act while the checks are due. The test runs
     `src/lem/app/landing/propose.py::run` on a record in a `tmp_path` state whose due step is
     `checks` and on which every later row of `src/lem/model/landing/phases.py::PREPARING`
     (review, filing) holds, so the checks are the only step before the proposal; it replaces
     `src/lem/app/landing/step.py::opened` with a context of that record and world, and
     `propose.act` with a recorder. It asserts the refusal `not-due` and an empty recorder.
     That `propose` is never due while the checks are due is held by the model level
     (`tests/model/test_due.py::test_in_preparing_every_row_before_the_due_one_holds`).
   - C023, the rule: `src/lem/model/criteria/plan.py::against` refuses a plan whose criteria
     are not the approved ones. Its git read is in task 5.
   Serves criterion 1. Files: `tests/unit/landing/green/test_checks.py` (new),
   `tests/unit/landing/test_review.py`.
4. **The proof.** One table test `proof` for C016 (a test that passes on the base, fails on
   the branch, cannot start on the base with 126 or 127, or passes on the base by a carried
   file: `src/lem/model/landing/checks_red.py::problem_of` and `overlaid`) with the input X013 (a
   missing exit on the base is not red: `src/lem/app/landing/checks_judge.py::criteria_of`), and
   C017 (no run without a test and its reason, with an uncommitted input, or with the base equal
   to the tip: `checks_red.precondition`); one table test `proof-verdict` over
   `src/lem/model/landing/green_proof.py` for C019, C020 and C021. C019 and C020 go through
   `src/lem/model/landing/review.py::decide`, so that a `review.refused` that drops its call of
   `green_proof.refused` goes red, with these inputs: one verdict for each test is taken; a
   criterion with two distinct test lines and a verdict for one of them is refused; one command
   under two criteria asks two verdicts, and one verdict for both is refused; the same line two
   times under one criterion asks one; a duplicate verdict and a verdict for evidence that is not
   there are refused. C021: a changed test file, base exit or kept branch output expires the
   verdict; changed words of the output do not (`green_proof.evidence`, then `green.found`).
   Serves criterion 1. Files: `tests/unit/landing/green/test_proof.py` (new),
   `tests/unit/landing/test_review.py`.
5. **The cases with real git.** Each in a throwaway repository
   (`tests/fakes/repo.py::RealRepo`, bound to Lem's git adapter as
   `git_cli.bind(Place(checkout, home, environ=git_env()))`). At the contract level, in
   `tests/contract/test_landing_git.py` (new): C010 (a check command that changes a tracked file
   or makes a commit gives `tracked-change` from
   `src/lem/app/landing/checks_judge.py::tree_refusal`, and the checks remove the untracked
   files their commands leave: `src/lem/app/landing/checks_tree.py::swept`), the git read of
   C023 (`src/lem/app/landing/checks_plan.py::verified` refuses a plan at the tip whose criteria
   section is not the record's, and takes one that is), and X014 (a commit of backlog items only
   carries the checks, a code commit does not: `src/lem/app/landing/item_carry.py::chain` and
   `checks.holds`). At the journeys level, in `tests/journeys/landing/test_proof_run.py` (new),
   as its row's `night` says: C022 (the two-worktree proof run maps the exits, lays only the
   test files over the base, and removes its own worktrees:
   `src/lem/app/landing/checks_criteria.py::red` with `checks_red_places`). The two journeys that
   hold C010 where it acts stay whole: the guard
   `tests/journeys/landing/test_checks.py::test_the_checks_remove_what_their_commands_leave`, and
   `test_a_command_that_changes_the_tree_it_judges_is_refused`, which reads the `refused` outcome
   that `checks_verdict.Judgment.judged` records; the contract case holds the helpers, not that
   record.
   Serves criterion 1. Files: `tests/contract/test_landing_git.py` (new),
   `tests/journeys/landing/test_proof_run.py` (new).
6. **The old tests of the area that are left.** Read each test of the kept files of the area
   (`tests/unit/landing/test_green.py`, `test_bar.py`, `test_review.py`, `test_carry.py`,
   `tests/journeys/landing/test_checks.py`, `tests/journeys/landing/test_review.py`) against the
   new tests of tasks 1 to 5, by the rule above: delete each one the new tests hold whole, and a
   file that holds no test any more. The two journey guards of `docs/rulings/history.md`
   (`test_an_edit_of_lem_s_own_settings_gets_the_full_set_whatever_the_shape_says`,
   `test_the_checks_remove_what_their_commands_leave`) and
   `test_a_command_that_changes_the_tree_it_judges_is_refused` stay. A helper module no test
   imports any more goes too.
   Serves criterion 1. Files: the six named, and the helpers of `tests/unit/landing/` that they
   leave unused.

## Plan talk

Who argued the plan: the reviewer, Codex, `gpt-6.2-sol` at effort `high` (its pane's status line:
"GPT 6.2 Sol high"), the seat `codex/gpt-6.2-sol:high` of `.lem/settings.toml`, which sat alone;
and the defender, Claude Code, Opus 5.5 at effort `high` (its pane's status line). Two model
families. Seven turns, within the bound of 66. The turns are in `talk-turns.md` of the task
directory.

The list, as the reviewer numbered it, and how each question ended:

1. C015, `green_checks.shown` (any run) against `pr_criteria.proved` (all runs). Settled: the
   record with outcome `passed` and a test not red on the base cannot be written
   (`checks_red.problem_of`, `Red.ok`, `checks_judge.criteria_refusal`), and a refused record
   keeps `checks` due before `propose` (`checks.holds`, `phases.PREPARING`). Repaired in task 2,
   then refuted on its hold about a 127 exit. Settled by the two, not checked by the review.
2. C012, a test of `allowed` alone misses a `held` that skips it. Settled: the case runs
   `propose.run` with a recorder for the act (task 3). Settled by the two, not checked by the
   review.
3. Two builders' breaks of `src/` in one worktree. Settled: the tasks run one after the other
   (rules of every task). Settled by the two, not checked by the review.
4. C014, what the test of the pull request's text reads. A design choice, open after the talk:
   the plan's C014 reads the body against the record through the module's own functions
   (`pr_head.GREEN`, `Proposed.reasons`, `pr_decisions.line_of`; keys from
   `Proposed.reason_keys`); the reviewer's position: no case reads the proof lines of
   `pr_criteria.criterion_lines`, and a `line_of` that drops the actor passes, since the expected
   line comes from `line_of` too. The ladder settled it at level 0, the gate (checkable: row C014 names the proof and the actor, and the plan rewrites a case that stays green under its break): the reviewer's position, written into task 2. Decision 4 of the task.
5. C013, a reason with no words. Settled: `propose.made` on the inputs `green.found` makes, with a
   must-fix beside a stale review (task 2). Settled by the two, not checked by the review.
6. C018, a `Judgment.judged` that skips `reread`. A design choice, open after the talk: the plan
   tests `with_red` and `can_take` at unit level and keeps the journey
   `test_a_criterion_that_changed_while_the_checks_waited_takes_no_proof_of_the_old_one`; the
   reviewer's position: that journey starts with no earlier proof, so a `judged` that skips
   `reread` runs the proof again, `with_red` refuses it with the same `contract-moved`, and the
   journey cannot tell the two paths apart; only a case where the checks can reuse an earlier
   proof shows the skip. The ladder settled it at level 0, the gate (checkable: AGENTS.md, Checks, "the cheapest level that can show its failure", and no case of the plan could show it): the reviewer's position, written into task 3. Decision 5 of the task.
7. C010, a `judged` that ignores `tree_refusal`. Settled: the journey
   `test_a_command_that_changes_the_tree_it_judges_is_refused` stays by name (tasks 5 and 6).
   Settled by the two, not checked by the review.
8. C019 and C020 through `review.decide`, with two distinct lines under one criterion. Settled
   (task 4). Settled by the two, not checked by the review.
9. C004, `holds=None` on a listed bar against `bar_listed=False`. Settled: two inputs, two keys
   (task 1). Settled by the two, not checked by the review.
10. C008, the review's floor for a settings edit. Settled: `review.decide` with a `read` and a
    `full` review (task 2). Settled by the two, not checked by the review.
11. C009, a moved base with and without a strict rule. Settled (task 3). Settled by the two, not
    checked by the review.
12. C007, the tree comparison of `base.judged`. Settled (task 2). Settled by the two, not checked
    by the review.
13. X011, one unanswered read. Settled (task 1). Settled by the two, not checked by the review.
14. The levels of C022 and C023. Settled: C022 is a journey (night and release); C023's rule is a
    unit case and its git read a contract case (tasks 3 and 5). Settled by the two, not checked by
    the review.
15. The new folder outside `[tool.mutmut]`'s selection. Settled at the cause: the folder is
    `tests/unit/landing/green/`. Settled by the two, not checked by the review.
16. A table run's last line does not name the failed case. Settled: each break runs one case by
    its node id and names its failed assertion (rules of every task). Settled by the two, not
    checked by the review.

Each mechanism a repair added: the rule that the tasks run one after the other (question 3) sits
on the first decision, the break of each rule, which rests on the approved criterion's
`- no test:` line; the reviewer: a layer over that decision. The repair of question 15 changed the
decision of the folder (at the cause), which rested on the planner's choice only.

Raised, not argued: the load section says the unit tests start no process, but C011 starts
`/bin/sh` through `src/lem/app/landing/checks_output.py::ended` (How it holds the load).

Refused as unpriced: none.

What changed in the plan: the rules of every task (a rule tested through its caller, the break
of one case by its node id, the tasks one after the other, a text of the record read from the
record); task 1 (the inputs and keys of C004, X011's one unanswered read, the folder); task 2
(C005 through `review.decide`, C007 through `base.judged`, C008's floor, C013's inputs, C014 read
against the record, C015's records); task 3 (C009's moved base in two cases, C018 at `with_red`
and `can_take`, C012 through `propose.run`, C023's rule only); task 4 (C019 and C020 through
`review.decide`, with their inputs); task 5 (C023's git read, C022 as a journey, the journey of a
command that changes the tree kept); task 6 (that journey kept); How it holds the load; the
Decisions.

## Decisions

- The criterion takes `- no test:` and a break of each rule in the builders' reports, not test
  lines. `lem criteria red` refuses a test that passes on the base commit
  (`src/lem/model/landing/checks_red.py`, `PASSED`), and every new test passes there, since the
  base already holds the rules: no test line can hold this criterion. The break shows the one
  thing the line would: that the test fails when the rule is not there. The break runs the one
  case by its node id and names the assertion that failed, so that a red of another case or of a
  setup is not taken for it.
- The two unit guards of the lowered bar move to the green table, and their new cases hold
  each of their cases by key, not by the words of the reasons: the listed bar with no verdict
  and the review with no bar list are two inputs with two keys (the file as subject, and none).
  The ruling is about whether the request is green (`docs/rulings/history.md`, "A lowered bar
  ..."), and the feature's ask forbids a test of a sentence. The words they asserted are not
  held after this part.
- The two journey guards (the settings edit and the checks' sweep) stay where they are, and so
  does the journey of a command that changes the tree. Their rows (C008, C010) get new tests at
  the unit and contract level, which run in every landing, and the journeys also hold the whole
  path (the CLI, the floor of the brief, the recorded outcome, the next step), which a unit test
  does not.
- A rule is tested through the caller that acts on it (C005, C008, C012, C018, C019, C020): a
  test of a helper alone stays green when the caller stops calling it.
- C015 is tested on the records a run of the checks writes. A record with outcome `passed` and a
  test that is not red on the base cannot be written (`checks_red.problem_of`, `Red.ok`,
  `checks_judge.criteria_refusal`), so the difference between `green_checks.shown` (any run) and
  `pr_criteria.proved` (all runs) reaches no pull request, and no case builds that record.
- C022 is a journey, run each night and before a release, as its row says (`night`), and in the
  landing of a task whose diff changes or adds its case file (`tests/levels.py`, `chosen`); the
  other git cases (C010, C023's read, X014) are contract cases, run in every landing. C023's rule
  is a unit case of `plan.against`; only its read of the plan at the tip needs git.
- The tasks run one after the other: each builder breaks files of `src/` for a moment, in one
  worktree.
- The model and histories levels stay whole: the owner's word of 2026-12-08 keeps them
  (`57b1fc8cc`, "the model and histories levels"), and `tests/model/test_green.py` holds C013
  in part; task 2 writes C013 at unit level beside it, with a reason with no words.
- The new unit tests go into a folder of their own inside the old one,
  `tests/unit/landing/green/`, so that the later parts find the area by its name, the old
  `tests/unit/landing/` files shrink as their tests go, and the test selection of
  `[tool.mutmut]` in `pyproject.toml`, which names `tests/unit/landing`, takes the new tests with
  no edit (pytest runs with `--import-mode=importlib`, so a file name the old folder holds too is
  no clash).

## What it will not verify

- That the words of a reason, a refusal or the pull request read well: no test reads a
  sentence, by the feature's rule. The review reads the words.
- The time of the fast levels on main before and after: each builder gives the time of its own
  files only; the feature's last criterion measures the whole run.
- A rule of the list that this area names "no test" (part 6, "What the list leaves without a
  test", topics 1 and 8: a killed rerun, X001) stays without one.
- A mutation run: the new folder is in its selection, and the task runs none.

## The bar

- `tests/unit/landing/test_green.py`: its tests of the green verdict go; the green table of task 1 holds each by key, and the guard's line of `docs/rulings/history.md` names the new test.
- `tests/unit/landing/test_bar.py`: its tests of the lowered bar go; the green table of task 1 holds each by key, and the guard's line names the new test.
- `tests/unit/landing/test_review.py`: its tests of rows C005 to C021 go; tasks 2 to 4 hold each.
- `tests/unit/landing/test_carry.py`: its tests of row C007 go; task 2 holds each.
- `tests/journeys/landing/test_checks.py` and `tests/journeys/landing/test_review.py`: a test goes only when tasks 1 to 5 hold each of its assertions; the guards and the journey of a command that changes the tree stay.
