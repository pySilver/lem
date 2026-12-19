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

- **A test that a task removes for a reason that names a break (the same break as a kept test,
  or code that is gone) is tried against that break, by the agent that removes it, before the
  first review; when no kept test fails on it, it stays, or its line under `## The bar` (on the
  fast track, in the commit's message) names the break and the kept test that missed it.**
  The search: `tests removed`, `same break`, `removed test` and `The bar` in `agents/`,
  `skills/lem/` and `AGENTS.md`; one layer up, the readers of a `## The bar` line (the review's
  step 7, the repair builder's brief of a lowered bar in `skills/lem/stages/land-repair.md`) and
  the writer of a criterion's break (rule 2 of `agents/lem-tester.md`, "The break first", whose
  copy and runs the check reuses).
  - `agents/lem-tester.md`, rule 7 ("A case the change made useless goes"): the tester's step and
    its line under `## The bar`. Task 2.
  - `agents/lem-tester.md`, "Your report": the break of each removed test. Task 2.
  - `skills/lem/prompts/review.md`, step 7 ("The bar and the proof"): the review reads the break of
    each removed test as it reads a `caught by` line today. Task 2.
  - `AGENTS.md`, "Checks", the paragraph on the break of a criterion: one sentence for a removed
    test, when task 2's text makes it false. Task 2.
  - `skills/lem/stages/land-repair.md`: changes only if the review's entry changes what the repair
    builder reads; task 2 reads it and says.

## Tasks

1. **The measurement.** Serves criteria 1, 2 and 3. No tests: a measurement, no code. One builder
   replays real cuts and writes the table of criterion 1 into `measurement.md` in the task
   directory, with each source, and the summary table into this plan under `## The measurement`,
   committed. The cases:
   - PR 206 (`questions-on-plannotator/reviews/review-2.md:42-51`, merge review line 52; the cut
     in `tests/unit/owner/test_pick.py`, merged at `acdc630c6`, restored by PR 207 at
     `3804c34ba`);
   - PR 345, the two cuts (`tests-cut-to-breaks-worth-catching/reviews/review-1.md:72-89`, the
     missing record beside a session log and the plugin folder; `review-2.md:225-232,249-259`, the
     same-second owner decision, on `main` at `dfb645fed`);
   - PR 420 (`compatibility-tests-across-releases/reviews/review-2.md:11`, `review-3.md:1`), an
     input replaced inside a test, kept apart from a removed test;
   - the cuts of at least one task merged after PR 411 (`2bcefd7f9`), found by `tests removed`
     under `## The bar` of its plan or in its review's `bar` entries;
   - at least three cuts that the review held (for example three of the other pairs of PR 345's
     round 1), so that the check's cost and its false alarms on a right cut show.
   For each cut, two arms, each a fresh agent on today's seat (`lem seat show SLUG tester` and
   `reviewer`), in a probe (`lem probe add SLUG --at COMMIT`) at the commit the first review read:
   - *today's path*: the records of the real run (the round that found it, the repair rounds,
     the owner's interventions, whether it reached `main` and what restored it), and a fresh
     reading of the cut by today's review step 7 and the tester's rule 7, to see whether today's
     texts catch it before or at the first review;
   - *the check*: the proposed step, written once in `measurement.md` before any run, applied to
     the cut: make the break the reason names in a throwaway copy, run the kept tests, and say
     whether the cut stays.
   Time is the agent's wall clock from start to reply, tokens are its usage as the harness gives
   it, and every other number is a record's line. The builder removes each probe and copy it
   made. It ends with the verdict of the decision below, in one line, with its numbers.
2. **The texts, or none.** Serves criteria 2, 3, 4 and 5. No tests: a text for agents (criterion
   2) or no change (criterion 3). The lead first logs the decision "whether the check is added"
   from task 1's table. When it says add: one builder writes the rule of `## Rules and their
   places` into each place there, in the voice of each file, at the length the rule needs, and
   reads `skills/lem/stages/land-repair.md` for a repair that the new review entry changes. The
   break's copy and its patch stay in the task directory, as rule 2's do, and never reach a
   commit (the teammate persona's question in the second read). When
   it says no: no builder starts, and the report and the pull request say why with the table.

## Decisions the plan takes

- The first case is PR 345, not PR 378, on the record: `tests-cut-to-breaks-worth-catching`'s
  `task.json` names PR 345, and PR 378 is another task's. Kept from the handoff of the shape.
- "A gain" is a wrong cut that the check catches before the first review and that today's texts,
  read by a fresh review, do not catch before or at that review, or one that the real run let
  reach `main`. A cut that both catch in the same review round is no gain, whatever the round's
  cost; the table still shows the rounds and tokens, and the lead weighs them in the decision of
  task 2. Rests on the ask: "when the check buys nothing, add no instruction".
- The check, when added, lives in the tester's rule 7 and reuses the copy of rule 2's "The break
  first", so that a tester learns one way to break code. Rests on rule 2's text, which a tester
  reads already.
- The measurement's agents are Opus on the seats the settings name today. Rests on the owner's
  ruling "Opus only" for builders, and on the ask's "with current models".

## What it will not verify

- A rate. Five wrong cuts and a few right ones are cases, not a sample; the table says counts and
  never a percent.
- The owner's interventions of a run that did not happen: for the check's arm they are what the
  check would have changed in the real run, marked as a projection.
- Old pull requests are measured, not repaired (out of scope in `task.md`).
