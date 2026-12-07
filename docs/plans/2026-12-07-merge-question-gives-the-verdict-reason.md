# The merge question gives the verdict's reason

careful: yes, because the change adds a key to the merge read in the task's record, which the release before must still read right ("A task's record is lost or wrong"), and it changes the reason the owner reads when the merge agent gives a merge to him ("A decision that is the owner's is taken without him").

## Acceptance criteria

Size: full, because the merge read gets a new key, and two kinds of readers (the base's and the verdict's) each read the read, on the board, in the Inbox and in the merge.

1. When the merge agent calls the owner on a base that moved, the question in his Inbox gives the agent's own reason as its reason, and the move of the base in a line of its own after it.
   1. The pull request of export-notes is open, and `main` moves by commit 924d6c075 after its checks.
   2. The merge agent answers "Verdict: call. The request is not green, so the merge is yours." and, on its second line, "Base: safe. The one commit that moved touches only the wake duties."
   3. The question says "The merge agent calls the owner. The request is not green, so the merge is yours."
   4. Its last line says "main moved after the checks to 924d6c075; the merge agent reads the move as safe: The one commit that moved touches only the wake duties."
   5. The base sentence is in no other place of the question.
2. A merge question of a pull request that is not green names each reason why it is not green: the question of export-notes, proposed with the reason "the review does not cover this change", has that reason in its text, also when the merge agent's reason does not name it.
3. The sentence about the moved base stays where it is read today: after a merge of export-notes on 924d6c075, the line of the merge commit about the moved base, and the line that says which read covered that base, give "The one commit that moved touches only the wake duties."
4. A read that Lem 0.4.25 wrote still reads right after the update.
   1. Lem 0.4.25 recorded the read of export-notes on the moved base 924d6c075, with the base sentence in the place of the reason.
   2. The owner updates Lem, and the merge still waits for him.
   3. The merge commit's line about the moved base gives the base sentence.
   4. A merge question that Lem 0.4.25 sent before the update stays as it was, and no second question goes out.
   5. A question first sent after the update does not show the base sentence as the merge agent's reason: it says that the agent's reason is in the attached review, gives the reasons why the pull request is not green, and gives the base sentence in its own last line, as in criterion 1.
5. A read that this release writes on a moved base keeps the sentence about the base in the place where Lem 0.4.25 reads it, and the merge agent's own reason in a new place beside it: if the owner goes back to Lem 0.4.25 while the merge of export-notes waits, its merge commit's line still gives "The one commit that moved touches only the wake duties."
6. The board shows the merge agent's own reason for a call on a moved base: the review card of export-notes, its row in "Waits for you" and the line of its activity give "The request is not green, so the merge is yours.", and not the sentence about the base.

## How it works

```mermaid
flowchart TD
  A["The merge agent answers a call"] --> B{"Did the base move after the checks?"}
  B -->|"no"| C["The reason is the text after the verdict"]
  B -->|"yes"| D["The base sentence stays where it is today, and the reason after the verdict is kept beside it"]
  C --> E["The question gives the reason and each reason it is not green"]
  D --> E
  D --> J["The question's last line says that the base moved, with the base sentence"]
  D --> F["The merge commit and the covered base give the base sentence"]
  G["A read of Lem 0.4.25 on a moved base"] --> H["Its reason is the base sentence"]
  H --> F
  H --> J
  H --> I["The question gives each reason it is not green and points to the attached review"]
```

## Tasks

1. **The record and its two readings.** Criteria 3, 4 (its step 3) and 5. Files: `src/lem/records/landing/propose.py` (`MergeRead`), `src/lem/model/landing/merge_said.py`, `src/lem/model/landing/carry.py` (`moved`), and their tests under `tests/unit/`.
   - A new key on `MergeRead`, `verdict_why: str | None = None`: the merge agent's reason for its verdict, on a moved base. The docstring says that Lem 0.4.25 reads past it. `why` keeps its meaning of today: on a read with a `base_call`, the base sentence; on any other read, the verdict's reason.
   - `merge_said.answered` on a moved base with a call writes `base_call` and `why` as today (the `Base:` line's sentence), and `verdict_why`: the text after the verdict on its line, else None. No later line stands in for it (question 3 of the talk): on a moved base the lines after the `Base:` line name each commit that moved (`skills/lem/prompts/merge.md`, "When `moved` is not null, the lines right after the base line name what moved"), so the next line would give a commit as the verdict's reason. On a base that did not move it is as today, with no `verdict_why`.
   - Two functions in `merge_said`, the one place that knows the form: `verdict_why(read)` (the merge agent's reason: `read.verdict_why` on a read with a `base_call`, else `read.why`; None on a read of Lem 0.4.25 with a `base_call`, and on a read of another round that `merge_said.unrecorded` wrote) and `base_why(read)` (`read.why` on a read with a `base_call`, else None).
   - The two readers of the base sentence, `merge_call.moved_line` and `reconcile_coverage.on_other_tree`, read `why` as today, and do not change.
   - `carry.moved` makes a read with no `base_call`, so its `why` is `merge_said.verdict_why(read)`, the verdict's reason, and never the base sentence; it writes no `verdict_why`.
   - The two base lines are reached on two paths, and only on these (question 1 of the talk). Lem's own merge of the owner's word on a moved base never reaches them: `merge_evidence.base_side` with `approved` takes `merge_recheck.refusal`, so his merge waits for checks on the new base, and a clean rebase carries the read with no `base_call` (`carry.moved`), in Lem 0.4.25 too. The merge commit's line is the merge agent's merge of a read that says `merge` with `Base: safe` (`merge.decide`, where `base_side` without `approved` passes a safe read, then `merge_call.moved_line`). The line of the covered base is the owner's merge on GitHub of the call of export-notes (`reconcile_coverage.judged`: a merge `via` GitHub is no `owner_call`, so `on_other_tree` reads the safe read). The tests of criteria 3 and 5 take these two paths, each with a read of the new form and with that read decoded by the struct of Lem 0.4.25: `merge.decide` for a safe `merge` read, whose squash body holds the base sentence, and `reconcile_coverage.judged` for a GitHub merge of a safe call, whose line holds it.
   - Tests: the answer of criterion 1 gives a read with the base sentence in `why` and the verdict's reason in `verdict_why`; a bare `Verdict: call.` with a `Base: safe` line and then the line `- 924d6c075 SUBJECT: WHY` of a commit that moved gives `verdict_why` None and the base sentence in `why`; an answer on a base that did not move is as today; a read of Lem 0.4.25 on a moved base (no `verdict_why`) gives no verdict's reason and its base sentence; the new read, decoded with the struct of Lem 0.4.25 (the same fields without `verdict_why`), gives the base sentence in `why`, and the two paths above give it; `unrecorded` on a moved base is as today; a carried read of a moved-base call holds the verdict's reason in `why`.
2. **The readers of the verdict's reason, and the question.** Criteria 1, 2, 4 (its step 4) and 6. Files: `src/lem/addons/inbox/body.py` (`merge_said`), `src/lem/model/owner/merges.py` (`review_row`), `src/lem/board/views/panel/review.py`, `src/lem/board/views/panel/merged.py`, `src/lem/board/views/activity/tell_merge.py` (`said_by`), `src/lem/addons/inbox/merged_lines.py`, and their tests.
   - Each of these reads `merge_said.verdict_why(read)` in the place of `read.why` for a read that says call, and keeps `read.why` for a read that says merge (question 2 of the talk). Two kinds of read reach them. The question (`body.merge_said`) and the row (`merges.review_row`, through `merges.owner_called`) read the copy that `merge_calls.calling` makes, which for a read that says merge holds the landing rule's reason, Lem's, in `why`, beside the recorded `base_call`. The review card, the merged card, the activity line and the merged digest read the recorded read, where `why` of a read that says merge on a moved base is the base sentence, as today: the criteria name only a call, so that verdict's line does not change there. `merge_calls.calling` and its copy do not change: `merges.identity` hashes that copy for the question's review digest, and `Frozen` leaves a None `verdict_why` out of the JSON (`omit_defaults`), so the digest of a question sent before the update stays the same (criterion 4, step 4). The question's base line never reads the copy: see `body.merge_said` below.
   - `body.merge_said`: after "The merge agent calls the owner." comes the verdict's reason; with none (the old form), "Its reason is in the attached review." Then, when the proposal is not green (`landing.proposed.green` false), one line "Not green:" and each of `proposed.reasons`, one to a line. Last, for a read with a call on a moved base (`base_call` safe), one line: "BASE moved after the checks to SHORT; the merge agent reads the move as safe: SENTENCE", with BASE the base branch's name, SHORT the read's `base` cut as the board cuts a commit, and SENTENCE `merge_said.base_why` of the recorded read, `merging.counted(found.look)`, never of the copy `calling` gives, whose `why` may be Lem's reason (question 2). The question's facts (`RowFacts`) do not hold the base branch's name today: the builder brings it from where the landing reads it. A read that says merge (the landing rule gives the merge to him) gets the same not-green and base lines.
   - The branch removes `docs/backlog/the-merge-question-on-a-moved-base-gives-the-base-sentence-as-the-reason.md` with `git rm`: the criteria cover the item's whole run (the question gives the verdict's reason and each not-green reason, and the base sentence keeps a place of its own).
   - The review card (`panel/review.py`) shows a read of another round (`mergeread.another_round`) too: for that read it keeps `read.why`, its base sentence.
   - A test of criterion 4, step 4, beside `test_new_review_on_same_tip_withdraws_and_replaces_the_question` of `tests/unit/addons/outside/test_inbox.py`: a merge question sent for a read of Lem 0.4.25 on a moved base, looked at again by this release, is kept (no withdraw, no send), since the read's review digest is the same (decision 8).
   - Tests: criteria 1, 2, 4 (the question first sent for an old-form read) and 6 (the review card, the row's why, the activity line), each with a read on a moved base; the activity line of a moved base still says that the base is safe; a safe read that says merge, given to the owner by the landing rule (`branch.land = "owner"`), gives a question with Lem's reason after "The merge is the owner's:" and the base sentence in its base line, and for a read of Lem 0.4.25 the review digest of its question is the one Lem 0.4.25 made; the review card of a read of another round still gives its base sentence.

## Decisions

- **`why` keeps the base sentence on a moved base, and a new key `verdict_why` holds the merge agent's reason** (decision 7 of the task's log, the lead's pick after the experts split). The request says that `why` keeps its meaning for the old reader, and the two-release rule of `AGENTS.md` says that the release before still reads the record. In Lem 0.4.25 two readers take `why` of a safe read as the base sentence: `merge_call.moved_line`, into the merge commit that stays in `main`'s history, and `reconcile_coverage.on_other_tree`, which counts no safe read whose `why` is empty. So the base sentence stays in `why`, and the verdict's reason, which today is lost, takes the new key. The form the plan held first (the base sentence in a new key, `why` the verdict's reason) broke both readers of Lem 0.4.25. A second new key for the base sentence would repeat `why` with no reader in this release.
- **A question sent before the update keeps its words** (decision 8, both experts). A second question would only point to the review the first one already holds, and it would ask the owner the same thing twice.
- **The question keeps the move of the base, in its own last line** (decision 6). The owner needs the fact that `main` moved to decide the merge; in a labeled last line it is never read as the reason.
- **The question gives the reasons it is not green.** The item names them, and the owner's rule for a decision is that the page holds what he needs to decide ("A page that needs his read is a short, beautiful explainer with charts, so that he stays with the task and accepts nothing blindly."). They are the proposal's own short lines, one to a line.

## What it does not verify

- The look of the question in the Plannotator Inbox: a unit test reads the text that Lem sends, not the Inbox's page.
