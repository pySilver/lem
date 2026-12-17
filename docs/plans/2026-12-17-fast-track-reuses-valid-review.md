# Reuse a valid review on the fast track

careful: yes. The owner called the task careful. Task 1 reaches “A pull request says green when it should not” if Lem accepts an incomplete review.

## Acceptance criteria

Size: full, because a stale review could let a change pass without the required review.

1. On the fast track, Lem records a valid independent early review after the checks pass without a second agent when no test evidence needs judgment.
   1. The early reviewer finds a “should” issue in the removal of the weekly digest.
   2. The checks pass for that change. There is no test evidence to judge.
   3. Lem produces the usual formal review files with the same verdict, sources and findings. The developer sees the issue.
   ```mermaid
   flowchart TD
     A{"Checks passed?"} -->|"No"| B["No reuse"]
     A -->|"Yes"| C{"Valid early review and no test evidence to judge?"}
     C -->|"Yes"| D["Lem records the review"]
     C -->|"No"| E["Use the usual reviewer"]
   ```
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_early_work_of_its_run.py::test_a_pass_records_the_weekly_digest_should_without_a_second_reader` in `tests/unit/landing/test_early_work_of_its_run.py`
2. Lem uses the usual reviewer when test evidence needs judgment or the early review is missing, incomplete, invalid or stale.
   1. The checks run again on the same commit. Only the first run has an early review.
   2. The second run passes. Lem requires a review for that run.
   3. Reuse requires the exact run, commit, base, attempt, required review level and range of changes, with valid answers and sources.
   4. Lem still refuses a raw early answer as a formal review, even with no test evidence.
   ```mermaid
   flowchart TD
     A{"Does the review match and pass validation?"} -->|"No"| B["Use the usual reviewer"]
     A -->|"Yes"| C{"Test evidence to judge?"}
     C -->|"Yes"| B
     C -->|"No"| D["Lem can record the review"]
   ```
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_early_work_of_its_run.py::test_the_review_s_brief_takes_the_early_read_only_of_the_run_that_passed` in `tests/unit/landing/test_early_work_of_its_run.py`
3. A review counts once, with the same rules for defects, repairs, owner decisions and the independent merge review.
   1. A third consecutive review round finds a must-fix. Lem stops for the owner.
   2. The session resumes. Lem keeps the same stop and round count.
   3. The owner chooses repair. The defect still needs a fix before the pull request can show green.
   ```mermaid
   flowchart TD
     A{"Third consecutive round with a must-fix?"} -->|"Yes"| B["Wait for the owner"]
     A -->|"No"| C["Apply the usual review rules"]
     B -->|"Repair"| D["Fix and review again"]
     B -->|"Merge or drop"| E["Apply the owner's choice"]
   ```
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_early_work_of_its_run.py::test_the_third_must_fix_stops_once_across_starts_and_repair_keeps_the_defect` in `tests/unit/landing/test_early_work_of_its_run.py`
4. The owner's rulings require a check of the failure each required agent or instruction prevents with current models. This task applies that rule to the second reviewer.
   1. Compare real fast-track tasks with and without the second agent. Include the weekly digest example from the December 17 replay.
   2. Report elapsed time, token use, defects, repair rounds and owner interventions with their sources.
   3. Identify historical results, replay results and live measurements. Mark each untested effect.
   - no test: The owner's rule on required agents and instructions already applies on the base. A real task measures the second reviewer's work. See `TASK_DIR/comparison.md`.

## Rules and their places

**Only a valid early read of this run and change can supply the review after the checks.**

Search: `rg -n 'early_taken|review_early|early_brief|review_brief\.made|early-answer|land read' src tests skills/lem`.

- Task 1, under `src/lem/`: `app/landing/early_brief.py:read_of` gives the early inputs. `model/landing/early.py:track` checks the track. `model/landing/early_taken.py:run_of, counts` and `app/landing/review_early.py:taken` match the run. `app/landing/review_brief.py:made` has the current topics, range and proof. `app/landing/review.py:briefed` takes the decision after Jev. `app/landing/review_answer.py:active` refuses a raw answer. `model/landing/review.py:refused, decide` check the answer. `review_form.py:bar_refused` and `review_must.py:refused` check the counts and list. `green_proof.py:refused` checks the verdicts on the tests. For the report see `model/landing/propose_notes.py:titled, heads` and `model/landing/propose_lines.py:CALLED`.
- Task 2, `skills/lem/prompts/review.md`, “An early read” and the brief with `early`, and `skills/lem/stages/land.md`, steps 4 and 5, produce the answer and follow the result.

**Both ways to record the review count the round once and give the same next step.**

Search: `rg -n 'review\.run\(|review_changes\.|review_stop\.|matching_report|review_files\.report|review_run\.stop|review\.holds|land read' src tests skills/lem`.

- Task 1, under `src/lem/`: `cli/land/read.py:run` gives the thread link. `app/landing/step.py:held` checks the due step under the lock. In `app/landing/`, `review.py:run, taken, kept, stopped`, `review_answer.py:published`, `review_changes.py:started, recorded`, `review_stop.py:diffed, said` and `step_reply.py:finished` keep the answer and tell the session what comes next.
- Task 1 checks the readers. `model/landing/review_run.py:stop` counts archived rounds too. `model/landing/phases.py` takes the stop before a repair and requires a merge read on the proposal. `app/landing/review_files.py:matching_report` finds the Markdown by the accepted JSON for `merge_facts.py:review_texts_of`, `review_repair.py` and `addons/inbox/stop_parts.py`.
- Task 2, `skills/lem/stages/land.md`, step 5, acts on either result. `skills/lem/stages/land-repair.md`, step 5, takes a refusal from Jev.

## Tasks

1. **Record the independent review when its only work left is the copy** (criteria 1–3). Tests first. The command, its files and its next step show the result on the base. Use the landing unit cases around `tests/unit/landing/test_early_work_of_its_run.py`. Check the weekly digest's should, a bad answer or changed topic that would reach a reviewer as usable work today, and the third must-fix across starts. Keep the existing run, repair list and removed test cases meaningful when their fixture writes only JSON. Change the eligibility, dispatch and record sites of task 1 above. Use the ordinary review files and the ordinary decision and stop. With actual proof due, give the early answer a rejected bar in `t.py`, zero must-fix and `must: []`. The brief must say `early: null`. A valid answer for the same run goes to the reviewer with the proof. For decision 8, take the weekly digest pair and remove only `should`, cut the report after its title, or cut it before the should's bar call. Each gives a whole read. The intact pair keeps the issue and its call.
2. **Have the session start a reviewer only when the command requests one** (criteria 1–4). Tests after. The stage text follows the command's result, and its test is a real task (AGENTS.md). In the task 2 paths above, give the early reader the first line and the form of the findings in D2. Keep the report's words for a later round (step 5 of the review prompt). Tell the session to take a recorded result, including its stop, exactly as after `--record`. Keep the instructions for a reviewer who has proof to judge, a whole change to read or an older app's brief. The weekly digest task showed the need. For criterion 4 the lead completes D4 after both tasks, before the criteria record. On criterion 4's `- no test:` line the lead gives the reason and names the evidence as `TASK_DIR/comparison.md`. The reviewer gets that line in the plan (`prompts/review.md`, steps 1 and 7).

## Plan talk

The reviewer and the defender both ran Codex, GPT 6.3 Astra high, as the two panes showed. Same family. This machine's `.lem/settings.local.toml` chose the reviewer, `codex/gpt-6.3-astra:high`. Both paragraphs agreed with the criteria and the code.

2. Can a verdict on a test hide a defect the early answer left out? Task 1 and D2 now check the answer before the reviewer gets it (`44f1b5aa`). The reviewer said “at the cause”. At zero must-fix, `review_form.bar_refused` refuses the rejected bar in `t.py` before the verdict on `u.py` can satisfy the count. Both formal paths keep `review.decide`. Settled, `src/lem/model/landing/review.py:refused`, settled by the two, not checked by the review.
3. What makes the files complete? A design choice on D2, the same decision as question 2. Option A took a strict decode and a nonempty body after the first line. Yet `src/lem/model/landing/review_said.py:Said` supplies zero for a missing `should`, and the heading alone carries no issue. Option B requires explicit counts and a report that gives the finding and its bar call (`skills/lem/prompts/review.md`, step 8, and `skills/lem/stages/land.md`, step 6). The weekly digest's “Should 1” is the case. Decision 8, gate, chose B for both tasks. In a probe with the weekly digest, `review.decide` accepted zero without the key. It reads no Markdown. The report cut after the title still passed the nonempty check and lost the words for the notes.
4. Where does the review find the comparison? Task 2 and D4 assign the replay to the lead and name its evidence on criterion 4's line (`44f1b5aa`). The reviewer said “at the cause”. The build replay is due. Settled, `src/lem/model/criteria/lines.py:NO_TEST` and `skills/lem/prompts/review.md`, steps 1 and 7, settled by the two, not checked by the review.

No layer, unpriced addition or question raised after the list.

## Decisions

- D1. Decide inside the due `read` step, after `jev_items.asked`. Match the passed check's run, tip and base, the task, attempt, floor, current range and topics against the early brief. A new topic during the checks needs a fresh read even when the floor stays the same. A conflict resolution, a later test read and a standard task take their own paths. The base of the run and the merge base of the diff have different jobs (`propose_seen.span`). Decision 7 keeps the coverage of an accepted review (`review_cover.covers`).
- D2. Take the JSON and Markdown of that run together. Check the first line's run, tip and full range, and require a report after it. The December 17 sample has plain values and values in backticks. Decode the answer strictly after removal of only the verified run key. Require sources, empty early proof and a complete answer, including the list of must-fix defects. An early answer that names a test out of reach, in `out_of_reach` or as a should's title, asks to delete a test: give the reviewer the whole change with `early: null` (the owner's answer A at the review's stop of round 5). Before either use, check the early answer on its own. Reuse every check in `review.refused` except `green_proof.refused`, including the bar and the must-fix list. Only the verdicts on the tests wait for the reviewer. On any failure give the reviewer the whole change with `early: null`. A valid answer with proof due goes to the reviewer. Both formal paths still apply the whole of `review.decide` to the exact formal bytes before acceptance. Keep the refusal of raw submissions from criterion 5 of `docs/plans/2026-12-12-first-read-starts-with-the-checks.md`.

  Decision 8 (question 3). Check the keys of the early JSON before defaults apply. Require the fields of step 8 of `prompts/review.md` for an answered read, including explicit `must_fix`, `should`, `nit` and `proof: []`. `should_items` and `out_of_reach` stay optional as step 8 says. Keep the decoder of formal submissions as it is.

  Give the early report a `## Findings` section with a result even for a clean read and a separate `## Outside this change` with its list or `None`. Under Findings give each counted issue a labeled entry with its title, place and explanation. Match the entries to the three counts. Each should needs its own bar call, `under:` or `cheap:` with a reason, or `over` with its entry in `should_items`. The weekly digest's `### Should 1:` with its Where, Why and Bar call is one such entry. Keep the source's text. A summary, a title alone or a call in another entry cannot supply it. Match outside entries to `outside`. Use the project's heading and bar readers where they fit. This checks structure. The independent reviewer judges the words.

  An agent can omit a key or stop partway through the report. With the decoder defaults and a nonempty body alone, the weekly digest's issue can disappear from the count or the notes. On either path an incomplete pair gives `early: null`. An older pair that lacks the required parts costs a whole review. A complete pair needs no added agent, owner action or wait.

  A check of the combined answer alone loses the defect in task 1's case. A test skipped without good reason and a test that ran no case can occur in one change (step 7 of `prompts/review.md`). The second test's must-fix in `u.py` satisfies the count for `t.py` in `bar_refused`, and the builder never gets the repair of `t.py`. Criterion 2 requires a valid answer before either use. This changes where D2 checks it, with no extra agent or wait.
- D3. Put the early report under its source and run in `reviews/review-N.md`. The adjacent JSON must match the bytes Lem accepts. Keep retries safe after a partial write. Write the automatic span and round together at the revision after Jev. A separate start would advance that revision before `Context.write` records the round. Return the ordinary recorded result and next step. Only a brief calls for a reviewer. This saves one agent on a match and adds no owner action or wait.
- D4. The base already has the owner's exact rule (`f1d092ec4`, `docs/rulings/rulings.md`, first group). For criterion 4 the lead replays the six real inputs of December 17 from the early reviewers' transcripts against the build. Compare the formal answers and findings, time the replay and report the historical review spans, tokens, repair rounds and owner interventions with their sources. Append the build's commit and results to the task's `comparison.md` beside “Replay on the base”. Use the same inputs and list what the replay simulates. For each task show the command's result, whether it asked for a reviewer, the recorded round, defects and the report that supplies the notes. Give the source of each measure on each side. Mark each untested effect and separate any live measurement. The ruling is on the base and a unit case cannot measure the agent's work. The review can read the comparison directly without the lead's report.

## What this build cannot verify

A replay measures the work after the checks on saved inputs. Live time saved, later defects and any change to the owner's work after review need new live tasks. The independent merge agent still reads each proposal.
