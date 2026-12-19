# One Repair carries its fix, and round two gets its repair before the merge call

careful: yes, because a Repair starts a builder without new words of the owner ("A decision that
is the owner's is taken without him"), the review's round limits change ("A pull request says
green when it should not", "The landing lets through a change that should not land"), and the
landing's record gets the agent's offer and its binding, which Lem 0.4.35 must still read ("A
task's record is lost or wrong", and the two-release rule).

The request: task `repairs-carry-their-fix`, the agreed brief "First task with Opus" of
`.claude/reviews/2026-12-18/pre-public/how to simplify, by Astra 6.3.md`, on the owner's answers
Q5 A and Q9 A of 2026-12-18. It changes criterion 2.3 of
`docs/plans/2026-12-14-owner-repair-at-the-merge-gets-its-review.md` ("A Repair pick with no
note starts no builder") on his Q5 A.

## Acceptance criteria

Size: full, because the change adds a part to the merge agent's review and to the review's findings, changes what a Repair starts at the merge call and at the review's stop, changes the round limits of the landing, and adds keys to the landing's record.

1. When the merge agent calls the owner about a problem it knows how to fix, his merge question shows what failed, the risk, the fix it proposes, and whether Lem recommends Repair and why.
   1. Task `cut-the-docstrings` is proposed at commit `a1b2c3d`, and the merge agent's review says that criterion 2 still fails: 14 references to `surfaces.md` and `notes/*.md` stay.
   2. His merge question in the task's Inbox thread shows "Failure: criterion 2 fails: 14 comments still name `surfaces.md` and `notes/*.md`", "Risk: the docstrings point to files that no longer exist", "Fix: remove the 14 references; check the other plan files by their short names; change only comments and docstrings", and "Recommended: Repair", with its "Why:".
   3. When only the owner can judge something, such as how a page looks, the question shows "Check:" with what to look at in place of "Fix:", recommends no Repair, and his Merge or Not now after the look work as today.
   - no test: what the owner reads in his merge question (the failure, the risk, the fix or the check, Lem's recommendation); a line read wrong or lost shows in the question he reads, and no code acts on a landing question's recommendation; the fix his Repair sends is the fix the question showed, which criterion 5's test holds; a call with no fix or with Check: keeps the question of what to repair, a loud path where he is asked (criterion 4)
2. When the review stops after the third round in a row that left a must-fix, its question shows the same four parts for each open must-fix: what failed, the risk (what it breaks: an approved criterion, a sentence of the project's of what must never go wrong, what a person meets in the normal use of the change, a test that does not prove its criterion, or a secret in the change), the proposed fix, and Lem's recommendation with its reason.
   1. Task `keep-busy-probes` stops at round 3 with one must-fix: "the backlog item about a macOS firmlink names a defect the review disputes".
   2. The stop's question shows that failure, "Risk: the backlog keeps an item about a defect that nobody has shown", "Fix: remove that item from this branch; keep the change to probe cleanup", and "Recommended: Repair" with its "Why:".
   - no test: what the owner reads in the stop's question, and a recommendation that no code takes for him; a must-fix whose fix key is lost gives today's question and today's fix builder with the round's review; a fix that would change an approved criterion is held by the fix builder's judgment of scope (criterion 8) and by the verdict's check of the approved criteria
3. When a question shows a proposed fix, one Repair from the owner, by its choice in his Inbox or by typing "repair" in the task's own session, starts one builder with that fix at once and asks him nothing more; a note he adds goes to the builder as his own words beside the fix, and adds to it inside the approved criteria.
   1. The owner picks Repair with no note on the merge question of criterion 1, in his Inbox, or types "repair" in the task's session after the call.
   2. One builder starts. Its brief holds the proposed fix "remove the 14 references; ...", the merge agent's review, and the line that the owner gave no note.
   3. No question "What should the repair of cut-the-docstrings at commit a1b2c3d change?" goes to his Inbox, and the task's row on the board says that a builder makes the repair.
   4. Had he written the note "also check the plan files of 2026-11", the brief holds the fix and that note, as his words, apart from the agent's text.
   5. At the review's stop the same holds: a bare Repair sends the stop's proposed fix, the round's review and his note, if any, to the one builder of the fix.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_owner_repair_word.py tests/unit/landing/test_owner_word_proof.py` in `tests/unit/landing/test_owner_repair_word.py`, `tests/unit/landing/test_owner_word_proof.py`
4. A question that shows no proposed fix keeps today's path: a bare Repair asks him what to repair, and starts no builder before his answer. This holds for a merge question sent before this release, a call that shows "Check:", and a call whose agent named no fix.
   - no test: the criterion keeps the base's path on a question with no fix, so no test can fail on the base; its break (the lines of a repair with no fix in `repair_offer.shown` and `owner_offer.job_of`) failed no test on the base, so criterion 3's test now checks that the builder's job carries his words, and the old part of `test_a_bare_repair_asks_what_with_no_fix_and_starts_only_the_shown_fix_once` holds the question of what to repair
5. A Repair starts only the fix of the question the owner answered, while the review behind that question still matches the branch; on an older question it starts nothing, and his thread tells him that his answer was for an older review and links the question that waits now; one answer never starts two builders.
   1. The merge question shows the fix of review A of commit `a1b2c3d`.
   2. The base moves and a new merge review B reads the same commit `a1b2c3d`, with another fix; the Inbox question changes to show B.
   3. His Repair on the question of A starts no builder. His thread says that the answer was for an older review, with the link of the question of B, which waits for his answer.
   4. While review A still matches the branch (the base moved with no new review, or a new session of the task took the work), his Repair on A starts the builder with A's fix.
   5. The same answer read twice (by a session and by the one after it) starts one builder, never two.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_owner_repair_word.py tests/unit/landing/test_stop_answer.py` in `tests/unit/landing/test_owner_repair_word.py`, `tests/unit/landing/test_stop_answer.py`
6. The pull request lists the owner's Repair, with where and when he gave it, apart from the agent's proposed fix: "The owner answered Repair (his reply in the Inbox, 2026-12-18 13:47 UTC); the fix was the merge agent's: remove the 14 references ...". His Repair counts only with the proof Lem asks of his word now: his reply in the task's Inbox thread, or one whole sentence he typed in the task's session after the call. A fix that would change an approved criterion still waits for the owner to approve that change.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_owner_repair_lines.py tests/unit/landing/test_repair_lists.py` in `tests/unit/landing/test_owner_repair_lines.py`, `tests/unit/landing/test_repair_lists.py`
7. If review round 2 still finds a must-fix inside what the owner approved, Lem fixes it and runs round 3 before it offers the pull request; the review's stop comes only if round 3 also leaves a must-fix, and the merge after a clean round 3 is his or the merge agent's as today.
   1. Task `cut-the-docstrings`: round 1 leaves a must-fix, its builder fixes it, round 2 finds 14 references that the fix missed.
   2. Nothing is proposed, and the merge agent is not called: one builder fixes the 14 references, the checks run, and round 3 reads the fix.
   3. Round 3 leaves no must-fix: the task is proposed, and a fresh merge agent reads it.
   4. Round 3 leaves a must-fix: that is the third round in a row with a must-fix, and the review's stop asks the owner (criterion 2).
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_owner_repair_round.py::test_round_two_s_must_fix_gets_round_three_unless_out_of_scope_then_his_repair_stops[inside-what-he-approved]` in `tests/unit/landing/test_owner_repair_round.py`
8. If round 2 finds a must-fix whose fix would change what the owner approved, bring a new risk that needs his consent (one that the approved criteria and the plan's careful reasons do not cover), or take a step that cannot be undone (such as a push to another branch or a deleted branch), Lem runs no round 3: it opens the pull request marked not green, and the merge agent calls the owner with that reason.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_owner_repair_round.py::test_round_two_s_must_fix_gets_round_three_unless_out_of_scope_then_his_repair_stops[out-of-scope]` in `tests/unit/landing/test_owner_repair_round.py`
9. Lem still stops and asks the owner after three review rounds in a row that each leave a must-fix, also when the task starts its landing over, and the request still goes on as not reviewed after two review attempts in a row that get no answer; the step that starts the next round and the pull request's verdict read these limits from one place in the code.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_owner_repair_round.py` in `tests/unit/landing/test_owner_repair_round.py`
10. The builder that fixes a review's findings is not told that the next review round is the last one.
   - no test: a text for agents (`skills/lem/prompts/landing-findings.md`, step 4), whose test is a real task; the round limits it spoke of are code, held by criterion 7's test
11. A task that this release leaves with a Repair on record, from a merge question or a review stop, opens on Lem 0.4.35 with no error, and a Repair that carried a proposed fix waits there for no words of the owner's; a task that Lem 0.4.35 left with a Repair takes the same steps under this release as under 0.4.35, where a bare Repair with no fix still waits for his words (criterion 4).
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_owner_repair_word.py` in `tests/unit/landing/test_owner_repair_word.py`

## How it works

The landing after a review round, with this change:

```mermaid
flowchart TD
  R["A review round leaves a must-fix"] --> T{"Third round in a row with a must-fix?"}
  T -->|"yes"| S["The review's stop: failure, risk, fix, recommendation"]
  T -->|"no"| C{"Each fix of the round inside the approved criteria, no new risk, and can be undone?"}
  C -->|"yes"| B["One builder fixes them, the checks run, the next round reads it"]
  B --> R2{"Must-fix left?"}
  R2 -->|"no"| P["Proposed: the merge agent reads it"]
  R2 -->|"yes"| T
  C -->|"no, for one or more"| N["No edit, no next round: proposed not green, the merge agent calls the owner"]
  S -->|"Repair"| B
  P -->|"a call with a fix"| Q["His merge question: failure, risk, fix, recommendation"]
  N --> Q
  Q -->|"Repair"| B
```

## Rules and their places

- **A Repair starts work only from the offer of the question the owner answered: its tip, its
  merge read or its stop round, and the fix that question showed.** Search:
  `grep -rln -e ASK_REPAIR -e repair_key -e "what to repair" src skills`, then one layer up (the
  callers of `owner_repair.begun` and `filled`, `cli/land/repair.py`, `app/landing/stop_answer.py`)
  and one layer down (the records `records/landing/repair.py`, `StopAnswer`). Places, each owned
  by task 3 unless named: `src/lem/model/landing/owner_repair.py` (`session_step`, `begun`,
  `filled`); `src/lem/app/landing/owner_repair.py` (`run`, `act_of`, `filled`, `told`); `src/lem/cli/land/repair.py`;
  `src/lem/app/landing/stop_answer.py`; `src/lem/app/landing/review_repair.py` (`builder`,
  `following`); `src/lem/model/owner/merges.py` (`repair_key`); `src/lem/model/owner/due.py`,
  `merging.py`, `verbs.py`; `src/lem/app/owner/word.py`, `said.py`, `word_reply.py`;
  `src/lem/addons/inbox/body.py`, `merges.py`, `asked_for.py`, `note.py`, `prepare.py`,
  `source.py` (tasks 1 and 3); `src/lem/app/landing/pr_reviews.py` (the line of criterion 6);
  the board's lines of the question of what to repair, `src/lem/board/views/telling.py`,
  `where.py`, `panel/heads.py`, `panel/review.py` (`asked`), `checks/glance.py` (they keep their
  words for a question with no offer, and a line that prints the repair's `what` prints the
  agent's fix when the repair has one, never the bare pick that fills `what`, as
  `owner_repair.session_step` does); `src/lem/model/landing/start_said.py`; the Inbox's keep of a
  sent merge question across a change of session, `src/lem/addons/inbox/rules.py` (`matches`,
  `same`), with `asked_for.put_of` and `word_reply.answers` that read his reply on it (question 4
  of the talk); the stop's path, `src/lem/cli/land/answer.py` (`run`),
  `src/lem/app/landing/owner_proof.py` (`stop_heard`), `src/lem/app/owner/word_reply.py`
  (`replied`, `words_of`), `src/lem/app/owner/word.py` (`heard_words`, where a typed bare pick
  gives no note), `src/lem/model/landing/review_fix.py` (`holds`, `unchanged`) and
  `src/lem/app/landing/next.py` (`due_now`); the pull request's lines of his Repairs,
  `src/lem/app/landing/pr_reviews.py` (`read_repair`, `repaired_line`), `pr_results.py`
  (`review_line`), the body the merge edits, `merge_text.py` (`edited`) and `merge_notes.py`
  (`body_of`), and the end with no commit, `owner_repair_end.py` (`noned`); the texts
  `skills/lem/stages/land-owner.md`, `land.md` (step 5 and the builder's brief),
  `skills/lem/prompts/landing-gap.md` ("The owner's repair at the merge") and
  `skills/lem/harness/claude-code/ask-owner.md` (`inbox-reply`, step 1) (task 5).
- **The must-fix of a round before the stop go to a builder before any proposal only when the fix
  of each of them keeps every approved criterion, brings no new risk that needs the owner's consent
  (one that the approved criteria and the plan's careful reasons do not cover, such as a log line
  that writes a private value), and takes no step that cannot be undone; when one of them does not,
  the builder makes no edit at all, and the request goes on, not green, with that reason (decision
  15).** Search: `grep -rn -e "criterion change" -e "scope" -e "cannot be undone" -e
  "new risk" skills/lem/prompts/landing-findings.md skills/lem/stages/land.md src/lem/model/landing
  src/lem/app/landing/merge_facts.py`, one layer up (`green_review.fixes`, `review_cover.gone_on`)
  and one layer down (the record of the scope's end). Places: the fix builder's step 1 and its
  reply, `skills/lem/prompts/landing-findings.md` (task 5); the command that records the end and
  its record, `review_cover.gone_on`, `green_review.fixes` (task 4); the reason in the merge
  agent's facts, `src/lem/app/landing/merge_facts.py`, and `skills/lem/prompts/merge.md` (task
  4); `skills/lem/stages/land.md` step 5 (task 5).
- **A must-fix of a review carries its proposed fix, its risk and the criterion its fix would
  change, from the review agent's JSON to the stop's question.** Search: `grep -rn -e "class Must"
  -e "def findings" -e "class Finding" -e "def opened" src/lem`, one layer up (the stop's question,
  `addons/inbox/stops.py`, `body.py` `question`) and one layer down (`review_said.Said`). Places,
  task 2: `skills/lem/prompts/review.md`, `src/lem/model/landing/review_must.py` (`Must`,
  `findings`), `src/lem/records/landing/review.py` (`Finding`), `src/lem/addons/inbox/stop_parts.py`
  (`opened`), `stops.py`, `body.py` (`question`), and the recommendation's rule beside them.
- **The merge agent's review is read by its labels, and every place that builds or carries a merge
  read keeps the offer.** Search: `grep -rn -e "lines_of" -e "base_call_of" -e "gap_of" -e
  "MergeRead(" src/lem`, one layer up (`merge_brief.FOLLOW`, `proposal_carry.carried_read`) and one
  layer down (`records/landing/propose.py`). Places, task 1: `src/lem/model/landing/merge_said.py`
  (`base_call_of`), `merge_gap.py` (`gap_of`), `src/lem/app/landing/merge_brief.py` (`FOLLOW`),
  `src/lem/model/landing/mergeread.py` (`made`), `carry.py` (`moved`), `proposal_carry.py`
  (`carried_read`), `src/lem/records/landing/propose.py`, `skills/lem/prompts/merge.md`.
- **The landing's review limits come from one place: the rounds before the request goes on, the
  stop at the third round in a row with a must-fix, and the two silent attempts.** Search:
  `grep -rn -e ROUNDS -e SILENT_REVIEWS -e STOP_AT -e "two rounds" -e "the last one" src skills`,
  and one layer up (`review_cover.gone_on`, `green_review.fixes`, `review_stop`). Places, task 4:
  `src/lem/model/landing/review_due.py` (`ROUNDS`, `SILENT_REVIEWS`), `green_review.py`
  (`ROUNDS`, `SILENT_REVIEWS`, `fixes`, `review`), `review_cover.py` (`gone_on`,
  `resolution_held`, `later_held`), `review_run.py` (`STOP_AT`), `review.py` (module docstring),
  `front_stop.py` (docstring); the cases that hold the old limit or its words, which task 4 changes
  with it: `tests/unit/landing/test_review.py`
  (`test_a_resolution_of_a_conflict_gets_one_read_of_what_it_changed`),
  `tests/unit/landing/test_owner_repair_round.py`
  (`test_after_two_rounds_his_repair_gets_its_round_and_a_third_must_fix_stops`),
  `tests/model/test_carry.py` (`test_a_must_fix_the_newest_review_left_outlives_any_carry`); task
  5: `skills/lem/prompts/landing-findings.md` step 4, `skills/lem/stages/land.md` step 5,
  `land-owner.md` step 8, `conflict.md`.

## Tasks

1. **The merge agent's offer.** The merge agent's review of a call writes the four parts, each on
   a line of its own label (`Failure:`, `Risk:`, `Fix:` or `Check:`, `Recommended:` with its
   reason), after the verdict line, the `Base:` line of a moved base and the `Gap:` line of a gap,
   so that `merge_said.base_call_of` and `merge_gap.gap_of` keep the lines they read today; the
   reader finds the four by their labels, never by their place (question 10 of the talk).
   `merge_brief.FOLLOW` names the four lines and where they go. `lem land merge-review` reads them
   into the merge read on record (`mergeread.made`), as new keys beside the old ones, and
   `carry.moved` and `proposal_carry.carried_read` carry them with the read to a new tip, so that
   the question of a carried call shows the same offer. The merge question in the Inbox shows
   them, with `Recommended:` and `Why:` by `recommend.py`'s rule, and the choice Repair says that it
   sends the shown fix. Serves 1. Files: `skills/lem/prompts/merge.md`,
   `src/lem/records/landing/propose.py`, `src/lem/model/landing/merge_said.py`, `merge_gap.py`,
   `mergeread.py`, `carry.py`, `proposal_carry.py`, `src/lem/app/landing/merge_brief.py`, the
   reader of the merge review in `src/lem/app/landing/`, `src/lem/addons/inbox/body.py`,
   `src/lem/addons/inbox/recommend.py`. Tests after: the form of the parse decides where its cases
   go.
2. **The stop's offer.** The review agent writes, for each must-fix, its proposed fix, its risk (one
   of the five kinds of criterion 2, in a sentence) and the number of the approved criterion its fix
   would change, if any (`prompts/review.md`): three new optional keys of the review's input entry
   (`review_must.Must`, which refuses an unknown key today), carried by `review_must.findings` into
   three new optional keys of `Finding` (`src/lem/records/landing/review.py`) (question 8). The
   stop's question (`stop_parts.opened`, `stops.py`, `body.py` `question`) shows the failure, the
   risk, the fix and the recommendation of Lem, with its reason: Repair when each open must-fix of
   the round has a fix and none names a criterion its fix would change; else no recommendation,
   with the must-fix that keeps it. Serves 2. Files: `skills/lem/prompts/review.md`,
   `src/lem/model/landing/review_must.py`, `src/lem/records/landing/review.py`,
   `src/lem/addons/inbox/stop_parts.py`, `stops.py`, `body.py`, `src/lem/app/landing/review_stop.py`.
   Tests after.
3. **One Repair carries the fix.** `lem land repair` (merge call) and `lem land answer --round N
   repair` (stop) take a bare Repair on a question that showed a fix: the repair keeps the agent's
   fix and his note as keys of their own, his pick fills the old key of his words so that 0.4.35
   reads it and does not wait; the builder's `next` carries the fix, the review and his note
   (`src/lem/app/landing/review_repair.py`, `src/lem/model/landing/owner_repair.py`,
   `src/lem/app/landing/owner_repair.py`, `src/lem/app/landing/stop_answer.py`,
   `src/lem/records/landing/repair.py`, `src/lem/records/landing/record.py`). Its parts:
   - **His note** (question 9, decision 12). `lem land answer` takes his words as `lem land repair`
     does: `owner_proof.stop_heard` returns his word with his own words (`word_reply.replied` and
     `words_of` for a reply, the typed message for a typed word), and `StopAnswer` keeps them in a
     new optional key, which `review_repair.builder` puts in the brief. At the merge call and at
     the stop, a typed message that holds only the pick (the word "repair", with no other words)
     gives no note, and the brief says that he gave no note; a message with more words is his
     note. The old key of his words still takes the pick, so that Lem 0.4.35 reads a started
     repair.
   - **His word from the task's session only** (question 3). The repair act of `lem land repair`
     (`owner_repair.act_of`) and the Repair act of `stop_heard` set `Act.held`: a typed "repair"
     proves his Repair only in a session that holds the task, and a session of no task proves it
     only with `--reply`.
   - **The offer and its question** (questions 4, 5, 7). The question keeps the offer it sent,
     bound to its tip and the merge read's identity (`merges.identity`), or for the stop to its
     round and the stopped review's tip; a Repair on an older offer starts nothing; the offer stays
     while `kept_read` keeps its review. A sent merge question stays across a change of session
     alone, as a stop's question does today (`rules.matches`): the Inbox no longer withdraws it for
     a new session, so his reply on it stays on the record that `asked_for.put_of` reads, and
     `replies.py` wakes the live session for it. A Repair whose offer no longer holds is refused
     with its own code, which names the question that waits now (its thread and message, from the
     Inbox's record, which the command gives the app); the session answers in the thread with that
     link (`ask-owner.md`, `inbox-reply` step 1, task 5). At the stop, a Repair after the branch
     changed from the stopped review's tip (other than the items of the round, `stop_tip.written_paths`,
     or a clean rebase, `review_repair.gathered`) starts no fix builder: `review_repair.following`
     takes the check of `review_fix.holds`, so `lem land next` and the spawn give one answer, and a
     new round reads the changed branch as today.
   - **One builder for one answer** (question 6, decision 14). The merge path already refuses a
     second `lem land repair` while a repair runs (`merge_step.allowed`, since `his_merge` is false
     while the repair holds words; `test_criterion_1_his_repair_typed_after_the_merge_call_starts_one_builder`),
     and `stop_answer.refused` refuses a second answer for an answered round: neither changes. At
     the stop, a fix builder of his Repair that ends with no commit ends that Repair, as `lem land
     repair --none` does at the merge: `review_fix.holds` and `review_repair.following` name no
     second spawn for the same answer, and the stop's question comes back to him with the
     builder's reason.
   - **The pull request** (question 11). The details list each Repair of his on record, apart from
     the agent's fix: at the merge call (`Landing.repairs`, also one that ended with no commit) and
     at the stop (the `repair` answers of `Landing.answers`), each with his pick, the source of its
     proof (his reply or his typed sentence) and its time, beside the line of the round that read
     it (`pr_reviews.repaired_line`, `pr_results.review_line`). The same lines go into the body that
     the merge edits (`merge_text.edited`, through `merge_notes.body_of`), so that a merge after a
     Repair that ended with no commit shows it (decision 13). This also closes the backlog item
     `docs/backlog/the-guide-promises-a-repairs-line-for-a-repair-at-the-merge-that-made-no-commit.md`
     when the line covers its whole run, and the builder then removes it.
   - A question with no offer keeps the path of `ASK_REPAIR`.
   Serves 3, 4, 5, 6, 11. Tests first for 5 and 11: their cases (an old offer, an offer kept
   across a change of session, a second read of one answer, a 0.4.35 record) can be written before
   the code, and a red case tells the builder what to keep.
4. **Round two gets its repair.** One place holds the landing's round limits; `review_cover.gone_on`
   and `green_review.fixes` read it (question 12): the request goes on after two counted rounds
   (`review_due.counted`), as today, but when the newest counted round is the second, left a
   must-fix, and its fix builder ended none of the round's must-fix as out of scope, a third round
   is due before it goes on (decision 15: one must-fix out of scope decides the whole round); the stop at three in a row (`review_run.STOP_AT`) and the two silent attempts stay as they
   are. So two clean rounds and a tip they do not cover go on as today. The fix builder first
   judges the scope of every must-fix of the round, before its first edit: when the fix of one of
   them would change an approved criterion, bring a new risk that needs his consent, or take a
   step that cannot be undone, it makes no edit for any of them, and its reply ends the round as
   out of scope with that reason (question 2, decision 15); a command records that end with its
   reason, `green_review.fixes` gives the
   request's reason as not green with it, and `merge_facts.py` gives it to the merge agent, whose
   call names it. Serves 7, 8, 9. Files: `src/lem/model/landing/review_due.py`,
   `review_cover.py`, `green_review.py`, `review_run.py`, `src/lem/app/landing/merge_facts.py`,
   `skills/lem/prompts/merge.md` (the call that names the scope's end), the command that records
   the scope's end, and the three cases named under the rule of the round limits. Tests first for 7 and 9: a
   case of the rounds (round 2 with an in-scope must-fix names `read` after the fix, a must-fix
   ended out of scope goes on not green with its reason, round 3 in a row stops, two clean rounds
   go on) is a call of the model's functions.
5. **The texts of the landing.** `skills/lem/prompts/landing-findings.md` (the false last-round
   promise; step 1 and the reply: the scope of every must-fix is judged before the first edit, and
   when the fix of one of them changes a criterion, brings a new risk or cannot be undone, no
   must-fix of the round gets an edit, and the reply ends the round as out of scope with that
   reason, decision 15),
   `skills/lem/stages/land.md` step 5 and the builder's brief (the stop's fix, the review and his
   note), `skills/lem/stages/land-owner.md` ("His Repair at the merge call"),
   `skills/lem/prompts/landing-gap.md` ("The owner's repair at the merge": the agent's fix and his
   note, or his words alone on a question with no offer), `skills/lem/stages/land-repair.md` step 5,
   and `ask-owner.md` (the question of what to repair, and `inbox-reply` step 1: an answer to an
   older offer gets the thread line with the link of the question that waits now). Serves 3, 4, 5,
   8, 10. No test: stage texts, whose test is a real task.
6. **The documentation task.** The guides of `docs/` that tell the owner what Repair does at the
   merge question and at the review's stop, and what happens after round two: each sentence the
   change makes false, at the least `docs/merge.md` ("Repair it": the note that says what to
   change, and "Repair with no note") and `docs/when-lem-needs-you.md` ("choose **Repair** and say
   what to change in a note"), which become: a bare Repair sends the shown fix, a note adds to it,
   and a question with no fix still asks what to change (question 14). The writer takes it.

## Decisions the plan takes

- The agent's fix is text of the agent's, never his words: it fills no `--words` and no proof.
  His pick fills the old key of his words only so that Lem 0.4.35 reads a bare Repair as a
  started repair; this release reads the agent's fix from its own key.
- "Inside the approved criteria" is the fix builder's call, in its reply, after it read the
  criteria: the review already names the criterion or topic of each must-fix, and the builder is
  the one that knows whether its fix changes a criterion, brings a new risk that needs the owner's
  consent, or takes a step that cannot be undone (criterion 8). When one must-fix of the round is
  such a one, it makes no edit at all (decision 15). Lem records the call; the session does not
  judge it.
- A message of the owner's that is the one word "repair", typed in the task's session after the
  call, is one whole sentence of his message, and it gives no note (decision 12): today's typed
  proof takes it as it is
  (`src/lem/app/owner/word_typed.py`). Today that proof takes a repair typed in a session of no
  task too, since neither repair act sets `Act.held`; a bare Repair now starts a builder, so both
  set it, and criterion 6's "typed in the task's session" holds.
- A sent merge question stays in the Inbox across a change of session alone, as a stop's question
  does (`addons/inbox/rules.py`, `matches`). Today a new live session withdraws it and sends it
  again, and his reply on the first one then proves nothing, since `asked_for.put_of` finds the
  second; criterion 5.4 asks that his Repair survive a new session.
- At the review's stop with two or more open must-fix, one Repair sends every proposed fix of the
  round to the one builder. A bare Repair at the stop asks nothing today (`addons/inbox/body.py`,
  `REPAIR`; `app/landing/stop_answer.py`, `REPAIRED`), and it still asks nothing when a must-fix
  has no proposed fix: its builder gets the round's review for it, as today. Criterion 4's
  question of what to repair is the merge question's alone.
- A note of his that would change an approved criterion goes to the builder all the same, and the
  builder changes no criterion: it says so in its reply, and the change waits for his approval as
  any change of a criterion does (criterion 6, last sentence).
- On Lem 0.4.35, a Repair that this release recorded with a proposed fix holds his pick in the old
  key of his words: 0.4.35 starts its builder with the merge agent's review and that word, asks him
  nothing, and does not know the fix's own key.
- The stop's recommendation is Lem's rule (Repair when each open must-fix has a fix and none names a
  criterion its fix would change), not a model's verdict: the review already confirmed each
  must-fix against the code, and a rule keeps one source for the card. Its inputs are the review
  agent's: for each must-fix, its fix, its risk and the criterion its fix would change, keys of
  the review's JSON (`review_must.Must`) that `Finding` keeps.
- The round limit stays two counted rounds before the request goes on, with one exception: a
  second round whose must-fix are all inside the scope gets a third round (criterion 7). Two clean
  rounds and a tip they do not cover go on as today.
- A round 2 with one must-fix in scope and one out of scope gets no edit and no round 3: criterion
  8 is the narrower rule over criterion 7, as the owner's Q9 A, which both come from, says ("a
  change of scope or a new risk still comes to him at once"); his one Repair at the merge question
  then sends both fixes to one builder. No criterion's text changes (decision 15, by the experts,
  after the personas' 4 of 4 for the other way).

## What it will not verify

- The replays of the brief run as cases on records shaped like theirs, not as live tasks: only a
  live task can ask the owner. Which task holds each (question 13): PR 431 (round 2 in scope,
  then round 3 and the stop) is task 4's case of the rounds; PR 423 (one Repair on a merge
  call, one builder, his note apart from the fix) and PR 412 (one Repair at a stop, the note kept)
  are task 3's cases, at the app's level where the record alone cannot show it (`lem land answer`
  keeps the note, `lem land repair` keeps the fix); a reply read again after a new session, and a
  merge question kept across that session, are task 3's tests first (an app case of the answer,
  and a call of `rules.decide`). The merge hold while a repair runs, the end with no commit and the
  round after a commit are cases on the base (`tests/unit/landing/test_owner_repair_word.py` for
  the merge word after the repair ended,
  `test_owner_repair_round.py`, `test_stop_answer.py`, and for the hold while his repair runs
  `test_owner_repair_hold.py`, decision 11): the tester breaks the code first and
  writes `caught by` where one of them catches it, by rule 2 of the tester's rules. How many
  replies the owner saves is measured on the next real tasks, not here.

## Plan talk

Who argued the plan:

- Reviewer: Codex, model GPT 6.3 Astra, effort high, as its pane's status line showed them; seat
  `codex/gpt-6.3-astra:high` from `.lem/settings.local.toml` (this machine's choice). Another
  family than the defender's.
- Defender: Claude Code, model Opus 5.5, effort high, as its pane's status line showed them.

The say-back agreed with the criteria and the code: no question 1. The list, as the reviewer gave
it, and how each ended (repairs in `d5308fef5`):

2. The scope's end left out the new risk of criterion 8. Repaired (rule 2, the chart, tasks 4 and
   5), then **open**: the reviewer holds that task 4's wording still lets a mixed round 2 (one
   must-fix in scope, one out) reach round 3, which criterion 8 forbids, since `gone_on` decides
   once for the whole round. The defender had no refutation. Goes to `stages/plan.md`, step 5:
   decision 15, by the experts (both B, after the gate held it, the personas voted 4 of 4 for A,
   and the dialectic confirmed three breaks of A): one must-fix out of scope decides the whole
   round, with no edit and no round 3.
3. A typed "repair" proved his Repair from a session of no task (`Act.held` unset). Settled:
   both repair acts set `Act.held` (`word_typed.standing_word`). Settled by the two, not checked
   by the review.
4. A change of session alone withdrew a sent merge question, so his reply on it proved nothing.
   Settled: `rules.matches` keeps a sent merge question across a change of session, as a stop's.
   Settled by the two, not checked by the review.
5. Nobody told the owner why an old answer started nothing. Settled: a refusal of its own names
   the question that waits now, and `inbox-reply` step 1 posts its link. Settled by the two, not
   checked by the review.
6. One builder for one answer. Repaired (task 3), then **open**: the repair's premise on the merge
   path is false (`merge_step.allowed` refuses `lem land repair` before `filled`, since
   `his_merge` is false while the repair holds words); at the stop, a fix builder that commits
   nothing ends its span, `phases.due` names `review-fix` again, and a second span starts for one
   answer. Goes to step 5: decision 14, by the gate (checkable): the merge path keeps today's
   refusal, and at the stop a fix builder that commits nothing ends that Repair.
7. A Repair after the branch changed from the stopped review. Settled: `review_repair.following`
   takes the check of `review_fix.holds`. Settled by the two, not checked by the review.
8. The review's input refused a `fix` key. Settled: `review_must.Must` and `Finding` get the fix,
   the risk and the criterion its fix would change. Settled by the two, not checked by the review.
9. His note at the stop. Repaired (task 3), then **open**: a typed "repair" alone fills the note
   key with "repair" (`word.heard_words`), so the bare pick reads as a note, against criteria 3.2
   and 3.5. Goes to step 5: decision 12, by the gate (checkable, criteria 3.1, 3.2, 3.5): a typed
   message that holds only the pick gives no note.
10. Where the offer goes in the merge review. Settled: after the verdict, `Base:` and `Gap:`
    lines, read by label; the builders and carriers of a merge read keep it. Settled by the two,
    not checked by the review.
11. The pull request's line of his Repair. Repaired (task 3), then **open**: after a merge repair
    that ended with no commit, a direct merge of that tip never publishes the details again
    (`propose.details_published`); only `merge_text.edited` through `merge_notes.body_of` reaches
    the body, which task 3 does not name. Goes to step 5: decision 13, by the gate (checkable,
    criterion 6): the line goes into the body the merge edits, too.
12. The round limit for other reviews. Settled: two counted rounds still go on, with one
    exception, an in-scope must-fix of round 2. Settled by the two, not checked by the review.
13. Which task checks each replay of the brief. Repaired ("What it will not verify"), then
    **open**: the active merge hold is in `tests/unit/landing/test_owner_repair_hold.py`, not in
    `test_owner_repair_word.py`. Goes to step 5: decision 11, by the gate (checkable):
    `test_owner_repair_hold.py` is named for the hold.
14. The guides and the board's label. Settled: task 6 names the passages of `docs/merge.md` and
    `docs/when-lem-needs-you.md`; rule 1 names `panel/review.py` `asked`. Settled by the two, not
    checked by the review.

Mechanisms the repairs added, with the decision each sits on and the reviewer's word:

- `Act.held` on both repair acts (3): sits on "a bare Repair starts a builder" (criterion 3); at
  the cause.
- A sent merge question kept across a change of session (4): changes the decision of today's code
  (`rules.same`); at the cause.
- A refusal of an older offer that names the question that waits (5): a layer over the refusal
  of an old offer, cited by criterion 5.3; it stays.
- The wait while a fix's span is open (6): a layer over the open builder span of
  `spans.started`; open.
- Three keys of a must-fix (8): sit on the decision "the stop's recommendation is Lem's rule"
  (criterion 2, and the planner's choice); at the cause.
- The record of the scope's end with its reason (2): sits on "inside the approved criteria is the
  fix builder's call" (criterion 8); open.

After the ladder's picks (decisions 11 to 15), the searches of rules 1 and 2 ran again: the new
hits keep their rules as they are (`model/landing/green.py` and `green_words.py` give the reasons
of a changed criterion; `model/task/span_forms.py` names the job of the repair's builder).

No question was raised after the first turn. No addition was refused as unpriced.

What changed in the plan: rules 2 (the scope's end), 3 (a must-fix's offer) and 4 (the merge
review's labels) are new, and rule 1 and the round-limit rule name more places; task 1 places and
carries the offer; task 2 carries three keys from the review's input to the stop; task 3 has its
parts (the note at the stop, the task's session, the offer and its question, one builder, the
pull request); task 4 states the round rule and the scope's end; task 5 names `landing-gap.md`,
`land.md`'s brief and `inbox-reply`; task 6 names the guides' passages; the decisions and "What it
will not verify" follow.
