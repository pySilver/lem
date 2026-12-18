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
2. When the review stops after the third round in a row that left a must-fix, its question shows the same four parts for each open must-fix: what failed, the risk (what it breaks: an approved criterion, a sentence of the project's of what must never go wrong, what a person meets in the normal use of the change, a test that does not prove its criterion, or a secret in the change), the proposed fix, and Lem's recommendation with its reason.
   1. Task `keep-busy-probes` stops at round 3 with one must-fix: "the backlog item about a macOS firmlink names a defect the review disputes".
   2. The stop's question shows that failure, "Risk: the backlog keeps an item about a defect that nobody has shown", "Fix: remove that item from this branch; keep the change to probe cleanup", and "Recommended: Repair" with its "Why:".
3. When a question shows a proposed fix, one Repair from the owner, by its choice in his Inbox or by typing "repair" in the task's own session, starts one builder with that fix at once and asks him nothing more; a note he adds goes to the builder as his own words beside the fix, and adds to it inside the approved criteria.
   1. The owner picks Repair with no note on the merge question of criterion 1, in his Inbox, or types "repair" in the task's session after the call.
   2. One builder starts. Its brief holds the proposed fix "remove the 14 references; ...", the merge agent's review, and the line that the owner gave no note.
   3. No question "What should the repair of cut-the-docstrings at commit a1b2c3d change?" goes to his Inbox, and the task's row on the board says that a builder makes the repair.
   4. Had he written the note "also check the plan files of 2026-11", the brief holds the fix and that note, as his words, apart from the agent's text.
   5. At the review's stop the same holds: a bare Repair sends the stop's proposed fix, the round's review and his note, if any, to the one builder of the fix.
4. A question that shows no proposed fix keeps today's path: a bare Repair asks him what to repair, and starts no builder before his answer. This holds for a merge question sent before this release, a call that shows "Check:", and a call whose agent named no fix.
5. A Repair starts only the fix of the question the owner answered, while the review behind that question still matches the branch; on an older question it starts nothing, and his thread tells him that his answer was for an older review and links the question that waits now; one answer never starts two builders.
   1. The merge question shows the fix of review A of commit `a1b2c3d`.
   2. The base moves and a new merge review B reads the same commit `a1b2c3d`, with another fix; the Inbox question changes to show B.
   3. His Repair on the question of A starts no builder. His thread says that the answer was for an older review, with the link of the question of B, which waits for his answer.
   4. While review A still matches the branch (the base moved with no new review, or a new session of the task took the work), his Repair on A starts the builder with A's fix.
   5. The same answer read twice (by a session and by the one after it) starts one builder, never two.
6. The pull request lists the owner's Repair, with where and when he gave it, apart from the agent's proposed fix: "The owner answered Repair (his reply in the Inbox, 2026-12-18 13:47 UTC); the fix was the merge agent's: remove the 14 references ...". His Repair counts only with the proof Lem asks of his word now: his reply in the task's Inbox thread, or one whole sentence he typed in the task's session after the call. A fix that would change an approved criterion still waits for the owner to approve that change.
7. If review round 2 still finds a must-fix inside what the owner approved, Lem fixes it and runs round 3 before it offers the pull request; the review's stop comes only if round 3 also leaves a must-fix, and the merge after a clean round 3 is his or the merge agent's as today.
   1. Task `cut-the-docstrings`: round 1 leaves a must-fix, its builder fixes it, round 2 finds 14 references that the fix missed.
   2. Nothing is proposed, and the merge agent is not called: one builder fixes the 14 references, the checks run, and round 3 reads the fix.
   3. Round 3 leaves no must-fix: the task is proposed, and a fresh merge agent reads it.
   4. Round 3 leaves a must-fix: that is the third round in a row with a must-fix, and the review's stop asks the owner (criterion 2).
8. If round 2 finds a must-fix whose fix would change what the owner approved, bring a new risk that needs his consent (one that the approved criteria and the plan's careful reasons do not cover), or take a step that cannot be undone (such as a push to another branch or a deleted branch), Lem runs no round 3: it opens the pull request marked not green, and the merge agent calls the owner with that reason.
9. Lem still stops and asks the owner after three review rounds in a row that each leave a must-fix, also when the task starts its landing over, and the request still goes on as not reviewed after two review attempts in a row that get no answer; the step that starts the next round and the pull request's verdict read these limits from one place in the code.
10. The builder that fixes a review's findings is not told that the next review round is the last one.
11. A task that this release leaves with a Repair on record, from a merge question or a review stop, opens on Lem 0.4.35 with no error, and a Repair that carried a proposed fix waits there for no words of the owner's; a task that Lem 0.4.35 left with a Repair takes the same steps under this release as under 0.4.35, where a bare Repair with no fix still waits for his words (criterion 4).

## How it works

The landing after a review round, with this change:

```mermaid
flowchart TD
  R["A review round leaves a must-fix"] --> T{"Third round in a row with a must-fix?"}
  T -->|"yes"| S["The review's stop: failure, risk, fix, recommendation"]
  T -->|"no"| C{"Fix inside the approved criteria, and can be undone?"}
  C -->|"yes"| B["One builder fixes it, the checks run, the next round reads it"]
  B --> R2{"Must-fix left?"}
  R2 -->|"no"| P["Proposed: the merge agent reads it"]
  R2 -->|"yes"| T
  C -->|"no"| N["Proposed at once, not green: the merge agent calls the owner"]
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
  `filled`); `src/lem/app/landing/owner_repair.py` (`run`); `src/lem/cli/land/repair.py`;
  `src/lem/app/landing/stop_answer.py`; `src/lem/app/landing/review_repair.py` (`builder`,
  `following`); `src/lem/model/owner/merges.py` (`repair_key`); `src/lem/model/owner/due.py`,
  `merging.py`, `verbs.py`; `src/lem/app/owner/word.py`, `said.py`, `word_reply.py`;
  `src/lem/addons/inbox/body.py`, `merges.py`, `asked_for.py`, `note.py`, `prepare.py`,
  `source.py` (tasks 1 and 3); `src/lem/app/landing/pr_reviews.py` (the line of criterion 6);
  the board's lines of the question of what to repair, `src/lem/board/views/telling.py`,
  `where.py`, `panel/heads.py`, `checks/glance.py` (they keep their words for a question with no
  offer); `src/lem/model/landing/start_said.py`; the texts `skills/lem/stages/land-owner.md`,
  `land.md` and `skills/lem/harness/claude-code/ask-owner.md` (task 5).
- **The landing's review limits come from one place: the rounds before the request goes on, the
  stop at the third round in a row with a must-fix, and the two silent attempts.** Search:
  `grep -rn -e ROUNDS -e SILENT_REVIEWS -e STOP_AT -e "two rounds" -e "the last one" src skills`,
  and one layer up (`review_cover.gone_on`, `green_review.fixes`, `review_stop`). Places, task 4:
  `src/lem/model/landing/review_due.py` (`ROUNDS`, `SILENT_REVIEWS`), `green_review.py`
  (`ROUNDS`, `SILENT_REVIEWS`, `fixes`, `review`), `review_cover.py` (`gone_on`,
  `resolution_held`, `later_held`), `review_run.py` (`STOP_AT`), `review.py` (module docstring),
  `front_stop.py` (docstring); task 5: `skills/lem/prompts/landing-findings.md` step 4,
  `skills/lem/stages/land.md` step 5, `land-owner.md` step 8, `conflict.md`.

## Tasks

1. **The merge agent's offer.** The merge agent's review of a call writes the four parts
   (`Failure:`, `Risk:`, `Fix:` or `Check:`, `Recommended:` with its reason) in a fixed form under
   its verdict line; `lem land merge-review` reads them into the merge read on record, as new keys
   beside the old ones; the merge question in the Inbox shows them, with `Recommended:` and `Why:`
   by `recommend.py`'s rule, and the choice Repair says that it sends the shown fix. Serves 1.
   Files: `skills/lem/prompts/merge.md`, `src/lem/records/landing/propose.py`, the reader of the
   merge review in `src/lem/app/landing/`, `src/lem/addons/inbox/body.py`,
   `src/lem/addons/inbox/recommend.py`. Tests after: the form of the parse decides where its cases
   go.
2. **The stop's offer.** The review agent writes a fix for each must-fix (`prompts/review.md`), a
   new optional key of a finding (`src/lem/records/landing/review.py`); the stop's question shows
   the failure, the risk, the fix and the recommendation of Lem (Repair when each open must-fix of
   the round has a fix and none needs a criterion to change; else none), with its reason.
   Serves 2. Files: `skills/lem/prompts/review.md`, `src/lem/records/landing/review.py`,
   `src/lem/addons/inbox/stops.py` and the stop's parts beside it, `src/lem/app/landing/review_stop.py`.
   Tests after.
3. **One Repair carries the fix.** `lem land repair` (merge call) and `lem land answer --round N
   repair` (stop) take a bare Repair on a question that showed a fix: the repair keeps the agent's
   fix and his note as keys of their own, his pick fills the old key of his words so that 0.4.35
   reads it and does not wait; the builder's `next` carries the fix, the review and his note
   (`src/lem/app/landing/review_repair.py`, `src/lem/model/landing/owner_repair.py`,
   `src/lem/app/landing/owner_repair.py`, `src/lem/app/landing/stop_answer.py`,
   `src/lem/records/landing/repair.py`, `src/lem/records/landing/record.py`). The question keeps
   the offer it sent, bound to its tip and the merge read's identity (`merges.identity`), and a
   Repair on an older offer starts nothing; the offer stays while `kept_read` keeps its review;
   one builder for one answer. A question with no offer keeps the path of `ASK_REPAIR`. The pull
   request's line of the decision shows his pick and the agent's fix apart. Serves 3, 4, 5, 6, 11.
   Tests first for 5 and 11: their cases (an old offer, a second read, a 0.4.35 record) can be
   written before the code, and a red case tells the builder what to keep.
4. **Round two gets its repair.** One place holds the landing's round limits (the rounds before
   the request goes on, the stop at three in a row, the two silent attempts); `review_cover.gone_on`
   and `green_review.fixes` read it; the request goes on to `propose` after round 2 only when its
   must-fix needs a criterion to change or a step that cannot be undone, which the fix builder
   says in its reply and a command records. Serves 7, 8, 9. Files:
   `src/lem/model/landing/review_due.py`, `review_cover.py`, `green_review.py`, `review_run.py`,
   and the command that records the scope's end. Tests first for 7 and 9: a case of the rounds
   (round 2 with a must-fix names `read` after the fix, round 3 in a row stops) is a call of the
   model's functions.
5. **The texts of the landing.** `skills/lem/prompts/landing-findings.md` (the false last-round
   promise, and the reply that says a must-fix needs a criterion change), `skills/lem/stages/land.md`
   step 5, `skills/lem/stages/land-owner.md` ("His Repair at the merge call"),
   `skills/lem/stages/land-repair.md` step 5, and the part of `ask-owner` that names the
   question of what to repair. Serves 3, 4, 8, 10. No test: stage texts, whose test is a real
   task.
6. **The documentation task.** The guides of `docs/` that tell the owner what Repair does at the
   merge question and at the review's stop, and what happens after round two: each sentence the
   change makes false. The writer takes it.

## Decisions the plan takes

- The agent's fix is text of the agent's, never his words: it fills no `--words` and no proof.
  His pick fills the old key of his words only so that Lem 0.4.35 reads a bare Repair as a
  started repair; this release reads the agent's fix from its own key.
- "Inside the approved criteria" is the fix builder's call, in its reply, after it read the
  criteria: the review already names the criterion or topic of each must-fix, and the builder is
  the one that knows whether its fix changes a criterion. Lem records the call; the session does
  not judge it.
- A message of the owner's that is the one word "repair", typed in the task's session after the
  call, is one whole sentence of his message: today's typed proof takes it as it is
  (`src/lem/app/owner/word_typed.py`), and criterion 6 asks no more of it.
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
- The stop's recommendation is Lem's rule (Repair when each open must-fix has a fix and none needs
  a criterion change), not a model's verdict: the review already confirmed each must-fix against
  the code, and a rule keeps one source for the card.

## What it will not verify

- The replays of PR 431, PR 423 and PR 412 run as unit cases of the model on records shaped like
  theirs, not as live tasks: only a live task can ask the owner. How many replies the owner saves
  is measured on the next real tasks, not here.
