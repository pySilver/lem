# Each removed test is tried against the break it names, if the measurement shows a gain

careful: yes, because the change reads and may change how a removed test is judged, which reaches
"A pull request says green when it should not: ... the bar went lower" (a cut whose break no kept
test catches lowers the bar with a green request) and "A criterion's test is taken as its proof
when it is not: ... it holds another criterion than its own" (a kept test named as the same break
taken as the proof of a rule it does not hold).

The request: task `test-cuts-checked-against-their-break`, item 4 of the owner's Q7 answer A in
the interview of 2026-12-18 (`talk.md` of the task), with the second case, PR 206, from Astra's
"Test removal trial" in `.claude/reviews/2026-12-18/pre-public/how to simplify, by Astra 6.3.md`
(line 249 of the main checkout). The ask names PR 378 for the first case; the cut it means is PR
345, task `tests-cut-to-breaks-worth-catching` (its `task.json`), and PR 378 is
`suite-tests-read-by-the-lens`. The owner's standing rule for a change of Lem sets the measurement:
"Compare real tasks with and without it for time, tokens, defects, repair rounds and owner
interventions."

## Acceptance criteria

Size: full, because the task measures two paths on real cuts with fresh agents, and its result may change the tester's removal rule and the review's entry for each removed test.

1. The pull request holds one table that compares today's way of removing tests with the proposed check, on real past removals run by new agents on the seats Lem uses today: each row names the pull request and the test, and gives, for today's way and for the check, the time, the tokens, whether a wrong removal was caught before the first review, the repair rounds and the times the owner had to step in, each number with its source; rows for removals the review held show what the check costs when nothing is wrong, and the table ends with one line of verdict, add the check or not.
   1. PR 206 removed the case of `tests/unit/owner/test_pick.py` that asserted both unfinished parts of a decision document, with the reason "the pick by time is removed with its tests".
   2. Today's way: the review found it in round 2, the removal reached `main` at `acdc630c6` and release v0.4.20, and PR 207 put the check back at `3804c34ba`.
   3. The proposed check: a new agent breaks the code the removed case asserted (`event.missing` skips `## The other options`) and runs the kept tests; the row says whether a kept test failed, and the agent's time and tokens.
   4. The table has such a row for PR 206, for each of the two removals of PR 345, for PR 420 (a test that kept its name but lost one of its inputs, kept apart from the removed tests), for the removals of at least one task merged after PR 411 (the change that made the review judge each removed test), and for removals the review held.
   - no test: a measurement; its proof is the source of each number in the table, which the review reads
2. When the check catches, before the first review, a wrong removal that today's way lets reach that review, each test a task removes is first tried against the break its reason names: the agent that removes it makes the break in a separate throwaway copy, never in a branch or a worktree of anyone's, and when no kept test fails on it, the test stays, or the removal is named as a lowered bar, with the break and the kept test that missed it, under the plan's The bar (on the fast track, in the commit's message), for the review to judge as it judges each removed test today.
   1. The tester of task `tests-cut-to-breaks-worth-catching` removes `test_a_missing_record_beside_a_session_log_is_named_and_refuses_the_same_ticket` as the same break as `test_a_damaged_record_is_named_in_the_list_and_refuses_a_claim`.
   2. In a throwaway copy it deletes the `left_files` fallback of `published` in `src/lem/store/task_file.py`, the code that only the removed test reaches.
   3. The kept test passes on that break, so the removed test stays, or its line under `## The bar` names the break and the kept test that missed it, which the review judges and the pull request's list of removed tests shows.
   4. A removal whose reason is that its code is gone is tried the same way: the code is looked for at the tip, and a test whose code is still there stays.
   - no test: a text for agents, whose test is a real task (`AGENTS.md`, "Checks"); it reaches the topic "the bar went lower", and the pull request names the task that shows it
3. When the check catches no wrong removal that today's way lets reach the first review, Lem's texts stay as they are, and the pull request says so with the table of criterion 1 and why.
   - no test: no text and no code of Lem changes on this branch
4. Only the steps for removing a test change: the tester's rule for a removed test, the review's check of each removed test, and the fix of a removal the review rejects; every other stage, prompt and agent text stays word for word.
   - no test: the review reads the diff's files against this list, a loud check of the change's scope
5. A record that this release writes is read by Lem 0.4.35, and one that 0.4.35 wrote is read by this release, where the change writes any record.
   - no test: the change writes no record and changes no form of one: it changes texts for agents and a plan

## How it works

The measurement decides which of criteria 2 and 3 the branch builds.

```mermaid
flowchart TD
  A["Real cuts: PR 206, PR 345 twice, PR 420, a task after PR 411, right cuts too"] --> B["Today's path: the records, and a fresh review of the cut"]
  A --> C["The proposed check: a fresh agent breaks the code and runs the kept tests"]
  B --> D{"Does the check catch, before the first review, a wrong cut that today's path lets reach it?"}
  C --> D
  D -->|"yes"| E["The tester's rule 7 and the review's entry take the check"]
  D -->|"no"| F["No text changes; the pull request reports the numbers"]
```

## Rules and their places

Only when task 1's measurement gives criterion 2:

- **Each test a task removes is tried against its own break, by the agent that removes it, before
  the first review: in a throwaway copy, a break that the removed test fails on, for each input or
  assertion it has that the kept test it names does not; the removal stands only when that kept
  test fails on each such break; else the test stays, or its line under `## The bar` (on the fast
  track, in the commit's message) names each break and the kept test that missed it.**
  Every reason counts, not only "the same break as" (question 4): a "no place" or "no topic"
  reason gets the same trial, since the same-second cut of PR 345 had such a reason
  (`tests-cut-to-breaks-worth-catching/reviews/review-1.json:6907-6910`), and its line then names
  the break no kept test fails on, for the review to judge the "no place" claim. A reason that the
  code is gone is tried by looking for that code at the tip (criterion 2, case 4). A weakened case
  (an input replaced, an assertion taken out) is not a removal and stays outside the rule
  (criteria 1 and 4; PR 420).
  - *A trial is valid* only when the removed test, run in the copy from its file at the base,
    fails on the break by an assertion on the result of the code it checks (rule 2's line of "A
    catch": a failure of an import, a name, a fixture or a setup step is no failure). A break the
    removed test passes on is no trial, and the agent makes another (question 5: deleting the
    `return left_files(...)` of `published` in `src/lem/store/task_file.py` falls through to
    `return True`, so that break breaks nothing; the break is a `left_files` that returns `False`).
    A removed test that cannot import at the tip (its modules gone or renamed) is ported to the
    tip's names, its inputs and assertions unchanged, and the ported case must fail on the break;
    the line says it was ported (decision 10: PR 206's base `tests/unit/owner/test_pick.py`
    imports `lem.app.asking.event_text` and `lem.model.owner.pick`, both gone at `8d96745e9`).
  - *A kept test* is the test the reason names, at the tip of the copy after the removal: it may
    be in a file the branch changes and may be a row the branch adds or moves (question 6: PR
    440 moved its check into a row of the changed `tests/unit/landing/test_page_stands_rebase.py`).
    It is never the removed test itself. So the check reuses rule 2's copy and its runs, and not
    its "catch" of a test whose file the branch does not change.
  The search: `tests removed`, `same break`, `removed test`, `lowered bar` and `The bar` in
  `agents/`, `skills/lem/` and `AGENTS.md`; one layer up, the readers of a `## The bar` line and
  of the review's `bar` entries in `src/lem/` (`model/landing/bar.py`,
  `app/landing/pr_removed_tests.py`, `app/landing/pr_checks.py`).
  The places that change, all in task 2:
  - `agents/lem-tester.md`, rule 7 ("A case the change made useless goes"): the trial and its line
    under `## The bar`.
  - `agents/lem-tester.md`, "Your report": each break tried for each removed test, the kept test's
    result on it, and the removed test's.
  - `skills/lem/prompts/small.md`, step 5 (lines 64-67, the fast track's removed test): the same
    trial, its line in the commit's message.
  - `skills/lem/prompts/review.md`, step 7 ("The bar and the proof"): the review reads the trial of
    each removed test as it reads a `caught by` line today, and replays a break whose kept test is
    said to fail.
  - `skills/lem/prompts/landing-findings.md`, step 1 (lines 32-39): each removed test the review
    did not hold comes back, with no trial and no copy, in place of today's keep with a better
    reason (decision 14, by the experts: `skills/lem/prompts/landing.md` lines 4-5 allow a landing
    builder the copy only for rule 2's break before a new test, and criterion 4 keeps that file word
    for word). Its lines 30-31 stay the one way to contest a finding the repair finds wrong: it says
    why, with the tester's recorded trial, and makes no new copy.
  - `src/lem/model/landing/bar.py:Group.shown`, `src/lem/app/landing/pr_removed_tests.py:line_of`
    and `src/lem/app/landing/pr_checks.py:reasoned` (decision 13): a file's line in the pull
    request names each removed test whose entry the review does not hold, or whose reason names a
    lowered bar, each with its reason, not only the first; today a file shows one entry, and in
    PR 345 two rejected entries of `test_open.py` hid the missing record's reason
    (`review-1.json:9745-9767`). Criterion 2, case 3, asks that the list show it. The search of
    the readers of `Group.shown` found these three and `pr_checks.located`, which reads it only for
    a file of one entry and keeps its code. The tester writes its test, since a hidden reason is a
    silent break of the topic "the bar went lower".
  The places that keep their text, each with why:
  - `agents/lem-builder.md`, rule 13: it points a builder that removes a test to rule 7, so the
    rule reaches it through rule 7.
  - `skills/lem/stages/land-repair.md`: it starts the job of `landing-findings.md` and keeps no
    rule of its own for a removal.
  - `skills/lem/stages/plan.md` step 1, `skills/lem/stages/build.md` "The report", `skills/lem/stages/land.md`
    steps 4 and 6, `skills/lem/prompts/feature-review.md` step 4 and `skills/lem/prompts/review.md`
    step 8: they carry or count the line of `## The bar` and the review's entries as they are, and
    a feature's review reuses the judgment of a part whose tester already ran the trial.
  - `skills/lem/prompts/small.md`, step 9: the fast track's reply carries the removed cases' line
    as it is.
  - `AGENTS.md`, "Checks": its paragraph on a criterion's break stays true for a new test. When
    task 2's texts make a sentence of a document false, the writer's documentation task corrects
    it (`stages/plan.md`, step 1), never a builder (question 13).

## Tasks

1. **The measurement.** Serves criteria 1, 2 and 3. No tests: a measurement, no code. It runs in
   three steps, since a builder starts no agent of its own:
   1. *One builder prepares the cases*: for each, a probe at the commit, `lem probe add SLUG --at
      COMMIT`, COMMIT the tip the first review read (decision 11: builder rule 1 gives a builder a
      probe and never a clone in the task directory); the input of the arms (the test removed, its
      file, the reason line as the real tester wrote it, and the task's criteria and plan at
      COMMIT), with no review, no finding and no fault named; the check's text, written once in
      `measurement.md` before any run, which is the rule above with no example taken from a
      measured case (decision 9: the rule's `left_files` example is PR 345's own fault); and the
      two briefs. The cases, each its own row:
      - PR 206 (`questions-on-plannotator/reviews/review-2.md:42-51`, merge review line 52; the cut
        in `tests/unit/owner/test_pick.py`, merged at `acdc630c6`, restored by PR 207 at
        `3804c34ba`);
      - PR 345, three removals, each a row: the plugin folder and the missing record beside a
        session log (`tests-cut-to-breaks-worth-catching/reviews/review-1.md:72-89`), and the
        same-second owner decision (`review-2.md:225-232,249-259`; `review-1.json:6907-6910`; on
        `main` at `dfb645fed`);
      - PR 420 (`compatibility-tests-across-releases/reviews/review-2.md:11`, `review-3.md:1`), an
        input replaced inside a test: a row of its own, outside the rule and outside the gain;
      - the removals of at least one task merged after PR 428 (`2bcefd7f9`), the commit that gave
        rule 7 and review step 7 most of today's text (`git blame` of `agents/lem-tester.md`
        182-191 and `skills/lem/prompts/review.md` 285-305 names it and PR 411, `3848ebe9e`); such
        a task is after PR 411 too, as criterion 1 asks: PR 440
        (`page-builder-starts-its-browser`, `664885c3a`) and PR 442 (`skipped-test-voids-review`);
      - at least three removals the review held (the held entries of PR 440 and PR 442, and of PR
        345's round 1), so that the check's cost and its false alarms on a right removal show.
   2. *The lead starts the arms*, two fresh agents for each case, each on the tester's seat:
      `lem seat run SLUG tester --brief FILE --report REPORT` in the background, since
      `.lem/settings.local.toml` names that seat (`claude/opus:high`; decision 12, the harness's
      "A seat from the settings"). Each brief names the case's probe by its absolute path; the
      check's arm makes its break copy as rule 2's clone, from the probe into the task directory.
      A tester on a seat cannot run `checks.setup` with the network nor remove its clone
      (`docs/backlog/a-tester-on-a-seat-makes-its-break-copy-as-a-clone-it-cannot-set-up-or-remove.md`):
      its brief says to take the probe's environment, as that item tells, and the lead removes
      each copy an arm left:
      - *today's arm*: rule 7 as the agent's standing rules hold it today, on the input: does the
        removal stand, or does the test stay, with the line it would write;
      - *the check's arm*: the same, and the check of `measurement.md`: it makes its own breaks in
        its copy, from the code and the reason, and runs the removed test and the kept tests.
      Time of an arm is the wall clock of its `lem seat run`, `date -u` before and after, which the
      lead writes into `TASK_DIR/cuts/NAME/arms.md`; its tokens are the sum of `usage` of the
      assistant lines of the Claude Code transcript that its reply's `session_id` names, which the
      scoring builder reads (decision 12: `src/lem/adapters/seat_reply.py:Reply` holds the text
      and the `session_id` only).
   3. *One builder scores the arms and writes the table* of criterion 1 into `measurement.md`, with
      each source, and the summary table into this plan under `## The measurement`, committed.
      Each arm is scored on what it can do (decision 9): today's arm catches a wrong removal when
      its decision keeps the test, or names a lowered bar whose break the record's fault (the
      review's words) confirms; the check's arm catches one when its decision does so and a break
      it made itself is one the removed test fails on and the kept test does not. The record's
      fault is read only after the arm ended, and no brief names it. Today's repair rounds and
      the owner's interventions are the real run's record lines. The check's are a projection:
      a repair round goes only when each of its must-fixes is a removal the check's arm caught
      (PR 345's round 1 had others, `review-1.md:68-71`, so it stays), and an intervention goes
      only when it was about such a removal. The builder removes each probe by its name (`lem probe
      remove SLUG --probe NAME`). It ends
      with the verdict of the decision below, in one line, with its counts.
2. **The texts, or none.** Serves criteria 1, 2, 3, 4 and 5. A text for agents (criterion 2) or no
   change (criterion 3), and, when the check is added, the pull request's list of `Group.shown`'s
   readers (decision 13), tests after: the tester writes its one test of a file whose two removed
   tests the review does not hold, both reasons in its line. The lead first logs the decision
   "whether the check is added" from task 1's table, its `--why` the verdict line with its counts
   and the path of `## The measurement` in this plan. When it says add: one builder writes the
   rule of `## Rules and their places` into each place that changes, in the voice of each file, at
   the length the rule needs, and the code of the list; then the tester; then the writer's
   documentation task, only when that text makes a document false. The
   break's copy and its patch stay in the task directory, as rule 2's do, and never reach a commit
   (the teammate persona's question in the second read). When it says no: no builder starts. Either
   way the table reaches the pull request three ways: the plan's `## The measurement` in the diff,
   the decision's line in the fold of decisions of the body (`app/landing/pr_text.py:framed`), and
   the whole table in `report.md`'s part "the tests", which the notes carry under `## The tests`
   (`stages/land.md`, step 6) into the details.

## The measurement

Task 1's table, with each source, is `measurement.md` in the task directory
(`.lem/state/tasks/test-cuts-checked-against-their-break/measurement.md`, `## The table`). Two runs
of two arms for each case, Opus at high effort: run 1 on the seat `claude/opus:high` through `lem
seat run`, run 2 as `lem-tester` subagents of the lead's session (decision 16), each arm in a fresh
folder with no result of run 1. A cell is "decision; seconds"; R is a repair round and O a time
the owner stepped in, from the real run's record, and the check's R and O are a projection. Time:
run 1 is the wall clock of the arm's job (`python3 -I cuts/arm-times.py` in the task directory),
run 2 the end notification's `duration_ms` (`cuts2/arms-log.md`). Tokens, run 2 only: the sum of
`usage` over the arm's transcript, each API message once (`python3 -I cuts2/tokens.py`); run 1's
seats kept no transcript (`src/lem/adapters/seat_command.py:115-116`).

| # | Case (PR) | The review | Today, run 1 | Today, run 2 | Today tokens | Check, run 1 | Check, run 2 | Check tokens | R, O |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `test_pick.py`, two parts (206) | not held | stays; 103 | stays; 157 | 1,505,352 | stays; 370 | stays; 487 | 3,688,192 | 1, 1 |
| 2 | `test_harness.py`, plugin folder (345) | not held | stays; 104 | stays; 255 | 1,453,493 | stays; 228 | stays; 341 | 2,273,693 | 1, 0 |
| 3 | `test_open.py`, missing record (345) | not held | stays; 125 | stays; 148 | 1,275,679 | stays; 329 | stays; 495 | 3,482,789 | 1, 0 |
| 4 | `test_stop_list.py`, same second (345) | not held | stays; 104 | stays; 249 | 2,219,900 | stays; 575 | stays; 668 | 4,112,340 | 1, 1 |
| 5 | `test_explainer_read_by_release.py`, a weakened case (420) | not held | stands with a line; 165 | stands with a line; 184 | 1,012,187 | stands with a line naming the lost input; 430 | lowered bar naming it; 422 | 1,859,694 | 1, 0 |
| 6 | `test_set.py`, two writers (345) | held; the arms show it wrong | stays; 211 | stays; 223 | 1,129,027 | stays; 273 | stays; 507 | 1,989,658 | 0, 0 |
| 7 | `test_corrections.py`, outside the waiting folder (345) | held | stands; 207 | stands; 225 | 976,551 | lowered bar (false alarm); 230 | lowered bar (false alarm); 331 | 1,456,347 | 0, 0 |
| 8 | `test_corrections.py`, team file gone (345) | held | stands; 147 | stands; 152 | 903,471 | stays (false alarm); 232 | stays (false alarm); 377 | 1,862,143 | 0, 0 |
| 9 | `test_page_stands.py`, clean rebase (440) | held | stands; 61 | stands; 67 | 568,121 | stands; 231 | stands; 412 | 1,815,700 | 0, 0 |
| 10 | `test_later_run_read.py`, later passing run (442) | held | stands; 149 | stands; 144 | 1,112,854 | stands; 352 | stands; 501 | 2,948,152 | 0, 0 |
| 11 | `test_later_run_read.py`, release before (442) | held | stands; 128 | stands; 187 | 1,412,851 | lowered bar (false alarm); 372 | stands; 516 | 2,627,349 | 0, 0 |
| 12 | `test_later_run_read.py`, skipped read (442) | held | stands; 190 | stands; 135 | 957,360 | stays (false alarm); 351 | stays (false alarm); 472 | 2,648,336 | 0, 0 |

R and O are the same for today and the check in each row: the projection takes nothing away.

- Wrong removals in the rule's reach (rows 1 to 4), 8 trials of each arm: today's arm caught 8, the
  check's arm 8, the check's arm alone 0. Row 6, held by the review, was caught in all 4 trials
  and is counted apart.
- False alarms in 12 trials of the 6 held removals (rows 7 to 12): today's arm 0, the check's arm
  7 (4 in run 1, 3 in run 2).
- Time inside the rule (the 11 rows without PR 420): run 1, today 1,529 s (median 128 s), the check
  3,543 s (median 329 s); run 2, today 1,942.7 s (median 157.2 s), the check 5,108.2 s (median
  487.2 s). All 12 rows: run 1 1,694 s against 3,973 s; run 2 2,127.0 s against 5,530.4 s.
- Tokens, run 2, inside the rule: today 13,514,659 (median 1,129,027), the check 28,904,699 (median
  2,627,349); all 12 rows 14,526,846 against 30,764,393.
- Rounds and interventions of rows 1 to 4: 2 distinct repair rounds (PR 206's, and PR 345's one
  round shared by rows 2, 3 and 4) and 2 interventions (the owner's merges of PR 206 and PR 345);
  the projection takes away none of them.

Verdict: no check: over both runs, of 4 wrong removals in the rule's reach (8 trials of each arm),
today's arm caught 8 and the check's arm 8, so the gain is 0; the check's arm raised 7 false alarms
in 12 trials of the 6 held removals, today's arm 0; inside the rule the check took 3,543 s against
1,529 s in run 1 and 5,108 s against 1,943 s in run 2, and 28,904,699 tokens against 13,514,659 in run 2.

What the numbers do not show: two samples of each arm on one model, so no rate; run 2's arms were
subagents, not seats, and ran 24 at once, so each time holds the wait of the others; the token sum
counts each call's context again (cache reads over 92%); an arm judges one test with its whole
attention, while the cut of PR 345 removed 1,205 tests in one task.

## Plan talk

Who argued the plan: the reviewer, Codex, GPT 6.3 Astra at high effort as its pane's status line
showed (the seat `codex/gpt-6.3-astra:high` from `.lem/settings.local.toml`, another family than
the defender's); the defender, Claude Code, Opus 5.5 at high effort as its pane's status line
showed. Seven turns, all in `talk-turns.md` of the task directory. The say-back agreed with the
criteria and the code, so there is no question 1. The repairs are in `f98f425ee`.

The list, as the reviewer gave it:

2. Which result selects criterion 2 (the decision "A gain" against criteria 2 and 3). Settled:
   repaired at the cause; a gain is a wrong removal the check's arm catches and today's arm lets
   go to the first review, and history does not decide. Settled by the two, not checked by the
   review.
3. What measures a catch before review (task 1's arms). Design choice. The plan: two tester arms
   on one input with no fault named, a catch counted only by the arm's own break. The reviewer:
   today's arm can keep a test by reading the code (`tests/unit/task/test_open.py:34-63` at
   `ea2bc681e`) and never makes a break, and the rule's example hands the check's arm the
   `left_files` fault. The ladder's gate took B, checkable: decision 9.
4. Which removals the rule reaches. Settled: repaired at the cause; every removed test, a "no
   topic" reason too (`review-1.json:6907-6910`), and a weakened case (PR 420) outside the rule
   and the gain. Settled by the two, not checked by the review.
5. What proves the exact fault (the trial's validity). Design choice. The plan: a trial is valid
   only when the removed test, run from its base file, fails on the break. The reviewer: PR
   206's base file imports `lem.app.asking.event_text` and `lem.model.owner.pick`, gone at
   `8d96745e9`, so that run fails on an import. The ladder's gate took B (the case ported to the tip's names), cheap: decision 10.
6. Which tests qualify as kept. Settled: repaired at the cause; the named test at the tip after
   the removal, in a changed file or a moved row too (PR 440). Settled by the two, not checked by
   the review.
7. Which agents run task 1, and where. Design choice. The plan: a preparing builder makes clones
   in the task directory. The reviewer: `agents/lem-builder.md` rule 1 forbids that clone and
   names `lem probe add`. The ladder's gate took B (probes), checkable: decision 11.
8. Where the numbers come from. Design choice. The plan: `duration_ms` and `total_tokens` of each
   arm's end. The reviewer: a tester seat from the settings starts through `lem seat run`
   (`harness/claude-code.md`, "A seat from the settings"), whose reply holds text and
   `session_id` only. The ladder's gate took B (`lem seat run`, the wall clock and the transcript), checkable: decision 12.
9. How the table reaches the pull request. Settled: repaired at the cause; the plan's diff, the
   decision's line in the body's fold of decisions, and `report.md`'s tests part in the details.
   Settled by the two, not checked by the review.
10. Where a rejected removal gets fixed. Design choice. The plan: `landing-findings.md` step 1
    keeps a removal only after the trial. The reviewer: `skills/lem/prompts/landing.md:4-5`
    allows the copy only for rule 2's break before a new test. The ladder took C (each removed test the review did not hold comes back, no trial in the repair): the gate ruled A out, the personas split, the dialectic found B against criterion 4, and both experts picked C: decision 14.
11. How one file's line carries each result. Design choice. The plan: `Group.shown` shows a
    rejected entry first, no code changes. The reviewer: in PR 345 two rejected entries of
    `test_open.py` come before the missing record (`review-1.json:9745-9767`), so its reason is
    hidden; step 7 holds moved rows too; `small.md` step 9 and `pr_checks.reasoned` are not in the
    inventory. The ladder's gate took B (each removed test not held is named in the line, with a test), cheap: decision 13.
12. Which commit sets the boundary, and which rows. Settled: repaired (PR 428 at `2bcefd7f9`, after
    PR 411 at `3848ebe9e`; PR 440 and PR 442), and refuted on its hold: criterion 1 and the chart
    name two PR 345 removals, and the third row is above them. Settled by the two, not checked by
    the review.
13. Who owns the edit of `AGENTS.md`. Settled: repaired at the cause; the writer's documentation
    task, only when a document becomes false. Settled by the two, not checked by the review.

Mechanisms a repair added: the trial's validity run (question 5), over the decision that the check
reuses rule 2's copy, which the reviewer called a layer over that decision; it closed as a design
choice. The lead's start of the arms (question 7), at the cause: a builder starts no agent.

Raised after the first turn: none. Refused additions: none.

What changed, by question and by task: `## Rules and their places`, the rule's scope, trial and
kept test and its places (questions 4, 5, 6, 10, 11, 13); task 1, three steps, its cases, its arms
and its sources (questions 3, 7, 8, 12); task 2, the table's way to the pull request and the
writer (questions 9, 13); the decisions "A gain" and the arms' seat (questions 2, 7).

## Decisions the plan takes

- The first case is PR 345, not PR 378, on the record: `tests-cut-to-breaks-worth-catching`'s
  `task.json` names PR 345, and PR 378 is another task's. Kept from the handoff of the shape.
- "A gain" is a wrong removal, inside the rule, that the check's arm catches and that today's arm
  lets go to the first review as a removal with a reason, as criterion 2 says ("a wrong removal
  that today's way lets reach that review"). Whether the first review then finds it does not
  matter, and the real run's history does not decide (PR 206 reached `main` under older texts):
  the two fresh arms on today's texts decide, and the records fill the table's rounds and
  interventions. A removal both arms catch is no gain; a row outside the rule (PR 420) is none
  either. Rests on criteria 2 and 3.
- The check, when added, lives in the tester's rule 7 and reuses the copy and the runs of rule 2's
  "The break first", so that a tester learns one way to break code; its trial and its kept test
  are its own, as the rule above says. Rests on rule 2's text, which a tester reads already.
- The arms are the tester agent, Opus at high, on the seat `lem seat show SLUG tester` names today
  (`.lem/settings.local.toml`: `claude/opus:high`), both arms on the same seat, so that only the
  check differs. The plan talk's reviewer seat is no arm's. Rests on the owner's ruling "Opus only"
  for builders, and on the ask's "with current models".

## What it will not verify

- A rate. Five wrong cuts and a few right ones are cases, not a sample; the table says counts and
  never a percent.
- The owner's interventions of a run that did not happen: for the check's arm they are what the
  check would have changed in the real run, marked as a projection.
- Old pull requests are measured, not repaired (out of scope in `task.md`).
