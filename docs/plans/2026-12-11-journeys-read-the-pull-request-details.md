# The journeys read the pull request's details

careful: yes, because the owner called it careful, and the cases guard the topic "A pull request says green when it should not": a repair that reads the wrong place lets Jev's score, a filed must-fix or a criterion's test line go missing from what the merge agent reads, with the journeys still green.

## Acceptance criteria

Size: full, because eight journey cases in four files change, the task is careful, and the cut case changes what its second proposal carries.

1. The four journey files run green on the task's branch: `.venv/bin/python -I -B tests --level journeys tests/journeys/landing/test_review.py tests/journeys/landing/test_review_stop.py tests/journeys/test_skeleton.py tests/journeys/landing/test_fast_track.py` ends with 0 failed, and its collected count equals passed plus skipped.
   - no test: the change is test code with no product code under it; laid over the base commit, which has the code of 50490429e, the case passes there too; the four journey files hold it on the branch (.venv/bin/python -I -B tests --level journeys tests/journeys/landing/test_review.py tests/journeys/landing/test_review_stop.py tests/journeys/test_skeleton.py tests/journeys/landing/test_fast_track.py)
2. When a task tries to land more than once, the test reads the details file of the latest try, the one the task's record names, and fails if the text is only in the file of an earlier try.
   - no test: the change is test code with no product code under it; laid over the base commit, which has the code of 50490429e, the case passes there too; test_a_cut_after_the_pull_requests_edit_adopts_it_and_edits_it_no_more holds it on the branch (.venv/bin/python -I -B tests --level journeys tests/journeys/test_skeleton.py)
3. In both forms of the test where the checker scores a filed item (same defect and new defect), the item marked not worth fixing shows its score of 0.85 in the details file, and the test fails when that score is missing.
   - no test: the change is test code with no product code under it; laid over the base commit, which has the code of 50490429e, the case passes there too; test_jev_checks_the_contents_of_an_item_and_requires_its_reason_on_retry (same-defect and new-defect) holds it on the branch (.venv/bin/python -I -B tests --level journeys tests/journeys/landing/test_review.py tests/journeys/test_skeleton.py)
4. Each item the review files stays proved: in `test_the_review_sees_the_builders_item_and_files_a_different_defect_at_its_place` the three backlog paths, and in `test_file_asks_jev_before_its_one_commit_and_the_review_still_covers_the_tip` the line of `docs/backlog/the-notes-keep-a-stale-link.md`, are found in the details file; the body still opens with `**Green.**`.
   - no test: the change is test code with no product code under it; laid over the base commit, which has the code of 50490429e, the case passes there too; test_the_review_sees_the_builders_item_and_files_a_different_defect_at_its_place and test_file_asks_jev_before_its_one_commit_and_the_review_still_covers_the_tip hold it on the branch (.venv/bin/python -I -B tests --level journeys tests/journeys/landing/test_review.py tests/journeys/test_skeleton.py)
5. The review's stop stays proved: in `test_criterion_7_merge_with_the_findings_filed_lands_each_must_fix_as_an_item_on_main` each must-fix is a line under `## Filed in the backlog` of the details file, and the body still holds the `**Not green.**` head with its reason.
   - no test: the change is test code with no product code under it; laid over the base commit, which has the code of 50490429e, the case passes there too; test_criterion_7_merge_with_the_findings_filed_lands_each_must_fix_as_an_item_on_main holds it on the branch (.venv/bin/python -I -B tests --level journeys tests/journeys/landing/test_review_stop.py tests/journeys/test_skeleton.py)
6. A fast-track task's text stays proved: `test_a_fast_track_task_lands_and_each_step_is_the_due_one` finds the line `   - no test: the change keeps behavior; the suite holds it` and the notes line of `README.md` in the details file; both forms of `test_the_fast_track_checks_its_criterion_once_and_lands` find the criterion `1. CRITERION` and its line `` - `sh TEST`: passes on the branch, fails on the base commit `` there, and the `with-item` form finds `## Filed in the backlog` there; the `clean` form still checks the body's first fold at 20 lines or fewer.
   - no test: the change is test code with no product code under it; laid over the base commit, which has the code of 50490429e, the case passes there too; test_a_fast_track_task_lands_and_each_step_is_the_due_one and test_the_fast_track_checks_its_criterion_once_and_lands (clean and with-item) hold it on the branch (.venv/bin/python -I -B tests --level journeys tests/journeys/test_skeleton.py tests/journeys/landing/test_fast_track.py)
7. When a second try adds a decision, the pull request text on GitHub is updated once; if the landing stops just after that update, the next run sees the update is done, does not repeat it, and the text on GitHub still shows the new decision.
   1. The first proposal opens the pull request with notes `none`, and is cut after the open.
   2. The second proposal adds a decision line under `## Decisions`.
   3. The landing edits the body on GitHub once, and the cut comes after that edit.
   4. The next run adopts the edit and edits the body no more.
   - no test: the change is test code with no product code under it; laid over the base commit, which has the code of 50490429e, the case passes there too; test_a_cut_after_the_pull_requests_edit_adopts_it_and_edits_it_no_more holds it on the branch (.venv/bin/python -I -B tests --level journeys tests/journeys/test_skeleton.py)

## How it works

Since 50490429e a proposal writes two texts. The journeys read each fact in the text where the landing now writes it.

```mermaid
flowchart TD
  A["lem land propose"] --> B["The body on GitHub: the head, the results, the decisions"]
  A --> C["The details file the record names: the request, the criteria, the checks, the notes"]
  B --> D["The journey reads the head and the decisions here"]
  C --> E["The journey reads Jev's scores, the filed items and the test lines here"]
```

## Tasks

The change is test code of four journey files; no file of the application changes. So the
tester writes both tasks in one run, and no builder starts (decision 6 of the record).

1. **The details reader, and the review's cases** (criteria 1, 3, 4 and 5). Tests first: the
   code that writes the details is on the base since 50490429e, and these cases are the change.
   - `tests/journeys/test_skeleton.py`: one helper beside `World.record()` that gives the text of
     the file that `record()["landing"]["proposed"]["details"]` names, under `task_folder` (the way
     `src/lem/app/landing/merge_facts.py` resolves `pull_request_details`). It fails loudly when the
     record names no details file.
   - `tests/journeys/landing/test_review.py`:
     - `test_jev_checks_the_contents_of_an_item_and_requires_its_reason_on_retry`, both forms
       (line 700 today reads `Jev: 0.85` anywhere in `forge.bodies[1]`): in the details, among
       the lines of `## Filed as not worth it` up to the next heading, the one line that starts
       with ``- `docs/backlog/the-readme-names-no-licence.md` `` ends with `Jev: 0.85`
       (`propose_marks.titled` puts the score on that item's own line), so a score on another
       line, or the item under another heading, fails the case.
     - `test_the_review_sees_the_builders_item_and_files_a_different_defect_at_its_place`: the
       body on the forge (`world.forge.bodies[1]`) starts with `**Green.**` (criterion 4), beside
       the result's `green`, which a wrong head would leave true; the
       three backlog paths in the details (line 790); the merge brief's `filed` check stays, and
       the case also reads the brief's `pull_request_details` path and checks that it is the file
       the record names (card O2a).
     - `test_file_asks_jev_before_its_one_commit_and_the_review_still_covers_the_tip`: the body
       still starts with `**Green.**`; the line that starts with
       ``- `docs/backlog/the-notes-keep-a-stale-link.md` `` is found in the details and still ends
       with `Jev: 0.30` (card O3a).
   - `tests/journeys/landing/test_review_stop.py`,
     `test_criterion_7_merge_with_the_findings_filed_lands_each_must_fix_as_an_item_on_main`: the
     `**Not green.**` head with its reason stays a check of the body; each must-fix path is found
     only in the lines of `## Filed in the backlog` of the details, up to the next heading, so a
     path under `## Filed as not worth it` does not count (card O4a).
2. **The skeleton's and the fast track's cases** (criteria 1, 2, 6 and 7). Tests first, for the
   same reason.
   - `tests/journeys/test_skeleton.py`:
     - `test_a_fast_track_task_lands_and_each_step_is_the_due_one`: the body (`proposed["text"]`)
       still starts with `**Green.**`; the `no test` line and the notes line of `README.md` are
       found in the details, through the helper of task 1.
     - `test_a_cut_after_the_pull_requests_edit_adopts_it_and_edits_it_no_more` (criteria 2 and
       7): the second proposal's notes hold one decision line under a `## Decisions` heading
       (directions.md, "Keep the edit"), so the body changes, `update_pull` runs once and the cut
       comes after it; the third run adopts the edit (`update_pull` and `open_pull` each counted
       once), and the body on GitHub shows the decision. For criterion 2, in round 1 (cards O1a,
       O7a): the case keeps the details files of the earlier tries, checks that the record names
       the newest one and that the decision line is in it, and that the decision line is in no
       earlier try's file, so a reader of an older file fails. Then it runs the merge agent's
       brief (the skeleton's `brief` step, `lem land merge-review`) and checks that the facts'
       `files["pull_request_details"]` is that newest file (`merge_facts.texts_of` reads it from
       the record's proposal), so a brief that names an earlier try's file fails the case.
   - `tests/journeys/landing/test_fast_track.py`,
     `test_the_fast_track_checks_its_criterion_once_and_lands`, both forms (card O6a: nine cases
     in all): `1. CRITERION` and the `sh TEST` line in the details; the `with-item` form finds
     `## Filed in the backlog` in the details with the item's path and title two lines under it
     (card O5a); the `clean` form keeps its check of the body's first fold at 20 lines or fewer. The
     check that no line names the polish stays on the body, and in both forms it also reads the
     details: no line there starts with `- the polish pass` (the line of
     `pr_tests.polish_line`), since the checks fold that held that line before 50490429e is now
     in the details.

Each task's report names, for each changed check, the fact taken out by hand (in the code or in
the details file the case reads), the case's run with it out and its exact last line, and the
case's run with it back. No such edit is committed.

## Decisions

- **A (decision 6). The tester writes the change, and no builder starts.** The plan's two tasks are test
  code only. Rule 3 of `agents/lem-builder.md` gives every test to the tester, and the tester
  changes no file of the application; here there is no file of the application to change. Rests
  on: `git diff` of the branch will name only the four journey files and this plan.
- **B (decision 7). The criteria get `- no test:` lines that name their cases.** Laid over the base commit, a
  repaired case passes there too, since the base has the code of 50490429e, so `lem criteria red`
  refuses a `- test:` line for it. Each criterion's line names the cases that hold it on the branch,
  as `docs/plans/2026-12-06-agent-texts-hold-their-word-count.md` did for test code with no product
  code under it. The proof that a case reads a real fact is the by-hand check of each task's report.
- **C. Each moved check reads the details only** (Lem's decision 2 of the shape):
  `tests/unit/landing/test_short_body.py` proves at the unit level that the parts left the body.
- **D. Criterion 2 is proved in round 1** (cards O1a and O7a, his yes): the cut case is the only
  case with more than one proposal, and a new journey case with a second round would be one more
  slow case for the same check.

## What it will not verify

- A real pull request on GitHub: the journeys use the fake forge of `tests/journeys/test_skeleton.py`.
- The landing's rule that runs only the journey files a diff changes (out of scope, decision 1 of
  the record): this task's own landing runs all four files, since its diff changes them.

## Plan talk

Who argued the plan:

- the reviewer: Codex, `gpt-6.2-sol` at `high` effort (its pane's status line: "GPT 6.2 Sol
  high"), the seat `codex/gpt-6.2-sol:high` from `.lem/settings.toml`; one reviewer sat. Not the
  same family as the defender.
- the defender: Claude Code, Opus 5.5 at `high` effort (its pane's status line: "Opus 5.5 high").

The talk ran 5 turns (the bound is 18): the defender's first message, the reviewer's list of 4,
the defender's 4 repairs, the reviewer's 4 `closed`, and `nothing further`.

The list, as the reviewer numbered it:

1. **The merge brief after a retry** (tasks 1 and 2, criteria 2 and 4): no case proved which
   details file the merge brief names once two exist, so a brief that named the first try's
   file would pass both cases. Settled by a repair (8378b1f8f): the cut case runs the merge
   brief after its third proposal and checks that `files["pull_request_details"]` is the newest
   details file, the one the record names (`merge_brief.proposal_of`, `merge_facts.texts_of`).
   Settled by the two, not checked by the review.
2. **Jev's score on the item** (task 1, criterion 3): a search for `Jev: 0.85` in the whole file
   passes with the score on another line. Settled by a repair (1c2ae3e53): the line of
   `docs/backlog/the-readme-names-no-licence.md` under `## Filed as not worth it` ends with
   `Jev: 0.85` (`pr_outside.headed`, `propose_marks.titled`). Settled by the two, not checked by
   the review.
3. **The polish line on the fast track** (task 2, criterion 6): the checks fold, which holds
   `pr_tests.polish_line`, left the body in 50490429e, so the body's "no polish" check saw less.
   Settled by a repair (d346cad0f): both forms also check that no line of the details starts
   with `- the polish pass`. Settled by the two, not checked by the review.
4. **The Green head in the three-path case** (task 1, criterion 4): only the result's `green` was
   checked there, which a wrong head leaves true. Settled by a repair (de9fb8faf): the case checks
   that `world.forge.bodies[1]` starts with `**Green.**`. Settled by the two, not checked by the
   review.

No repair added a mechanism to the code: each is a check in a test file the plan already changes.
No question was raised after the first turn, and no addition was refused.

What changed in the plan, by task: task 1 gained the item-line check of question 2 and the body's
Green head of question 4; task 2 gained the merge brief's check in the cut case (question 1) and
the details' no-polish check of the fast track (question 3).
