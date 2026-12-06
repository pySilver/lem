# The owner's merge approval stands through a clean rebase

careful: yes, because it widens when the board server merges on the owner's standing approval with no second word of his ("The landing lets through a change that should not land: one a person should merge", "Lem changes a developer's repository without his word: a merge"), and his ruling "The approval stands through a moved base and a conflict" is the rule it must keep ("A change bends a ruling of the owner").

## Acceptance criteria

Size: full, because the change reaches the rule that decides when the board server merges with the owner's standing approval, and it closes two backlog items with one new fact of git.

1. The owner's approval of a pull request that no review covers stands through a rebase with no conflict, and the task merges on his first word.
   1. Pull request 192 is proposed not green at `033248df2`: no review covers its last commit.
   2. The owner says merge; origin's base moved, so Lem refuses the merge and keeps his approval.
   3. Lem rebases `033248df2` onto the new base with no conflict, to `47e66c7af`, and the checks pass.
   4. The new proposal says his approval stands, and no fresh read of the merge agent runs.
   5. The board server merges pull request 192 with no second word of his.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_approval_through_rebase.py::test_his_approval_of_a_tip_no_review_covers_stands_over_a_clean_rebase` in `tests/unit/landing/test_approval_through_rebase.py`, `tests/unit/landing/uncovered_story.py`, `tests/unit/landing/filed_story.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/duties/test_merge_after_clean_rebase.py::test_the_server_merges_his_approval_of_a_tip_no_review_covers_after_a_clean_rebase` in `tests/unit/board/duties/test_merge_after_clean_rebase.py`, `tests/unit/landing/uncovered_story.py`, `tests/unit/landing/filed_story.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_carry.py::test_his_approval_of_the_tip_proposed_before_carries_by_gits_merge_of_it_alone` in `tests/unit/landing/test_carry.py`
2. The owner's approval stands through two or more rebases with no conflict before the next proposal.
   1. The owner approves pull request 140 at `a1`, and its proposal keeps his approval after one clean rebase, at `a2`.
   2. Origin's base moves twice before the next proposal; Lem rebases `a2` to `a3`, then `a3` to `a4`, each with no conflict.
   3. The proposal at `a4` says his approval stands.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_approval_through_rebase.py::test_his_approval_a_proposal_carried_stands_over_two_more_clean_rebases` in `tests/unit/landing/test_approval_through_rebase.py`, `tests/unit/landing/uncovered_story.py`, `tests/unit/landing/filed_story.py`
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_git.py::test_gits_merge_of_the_approved_tip_is_the_tree_of_each_clean_rebase_and_of_no_repair` in `tests/contract/test_git.py`
3. When the rebased change is not his approved change on the new base, his approval ends as today, and the proposal says why.
   1. The owner approves pull request 150 at `b1`.
   2. The run on the new base is red, and a builder's repair commit `b3` changes `src/report.py`; no review reads it.
   3. The proposal at `b3` says his approval ended, with the reason, and the merge waits for him.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_approval_through_rebase.py::test_a_repair_no_review_read_after_a_red_run_on_the_new_base_ends_his_approval` in `tests/unit/landing/test_approval_through_rebase.py`, `tests/unit/landing/uncovered_story.py`, `tests/unit/landing/filed_story.py`
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_git.py::test_gits_merge_of_the_approved_tip_over_a_conflict_carries_nothing` in `tests/contract/test_git.py`
4. The backlog items `his-word-to-merge-a-tip-no-review-covers-ends-at-one-clean-rebase.md` and `a-proposal-of-a-rebased-tip-ends-his-approval-after-two-more-clean-rebases.md` leave `docs/backlog/` in this branch.
   - no test: the criterion is two files that leave the branch; `git ls-files docs/backlog` lists neither.

## How it works

The proposal after a rebase asks git one more question: is git's merge of the tip the owner approved onto origin's base, as it is now, the tree of the tip now?

```mermaid
flowchart TD
  A["A new proposal after a rebase"] --> B{"Did the owner approve the tip proposed before?"}
  B -->|"no"| X["Nothing of his to keep"]
  B -->|"yes"| C{"Does a carry of today hold?"}
  C -->|"yes"| S["His approval stands"]
  C -->|"no"| D{"Is git's merge of his tip onto the base now, with no conflict, the tree of the tip now?"}
  D -->|"yes"| S
  D -->|"no"| E["His approval ends, and the proposal says why"]
```

## Tasks

1. **The carry of his approval from the tip he approved.** A new fact that the propose step
   gathers in its own `Facts` (`src/lem/app/landing/propose.py`), before `propose.decide`, and
   passes to `proposal_carry`: whether git's merge-tree of `landing.proposed.tip` onto
   `world.base` is clean and is `world.tree`, with the tip holding origin's base
   (`world.base_in_tip`). No other step runs it, since only `propose.decide` reads it (decision 4
   of the task, from question 4 of the talk). It runs only where its answer can count: his
   approval on record is of the tip proposed before, the tip now is another commit, and the tip
   holds origin's base; else the fact stays unset. The tip proposed before is a commit that git
   has: origin's task branch holds it until the next proposal replaces it, and after a push that
   a forge error cut, the branch's reflog does; a missing object is `Unanswered`, a loud fault of
   the propose step. `carry.proposed_carries` (`src/lem/model/landing/carry.py`)
   takes that fact as one more way the tip proposed before carries onto the tip now, and only
   while his approval on record is of that tip (`landing.standing.tip == landing.proposed.tip`):
   so `proposal_carry.carries` keeps his approval, and `carry.read_carries` keeps the merge
   agent's read over the same rebase for a merge that is his. A task with no approval of his
   carries its read as today (question 1 of the talk). The read carries by the new fact only
   when his approval still stands after the new proposal (`merge_approval.judgment` at that
   proposal finds no reason it ends); where the same proposal ends it, the read carries only by
   today's proofs, and else a fresh read runs (decision 5 of the task). Unit cases of the rule in `tests/unit/landing/test_carry.py` and
   `tests/unit/landing/test_approval_through_rebase.py` for criteria 1 to 3 (each new case fails on
   the base commit for criteria 1 and 2), and one case with real git in a throwaway repository
   (`tests/contract/` or `tests/journeys/`, as the existing cases of `merge_tree` are placed) that
   shows the fact on a clean rebase, on a rebase after a repair commit, and on a conflict. One
   unit case in `tests/unit/landing/test_carry.py` gives a green proposal at `a2` a `merge` read
   and no approval of his, rebases it twice with no conflict, and finds no read carried at `a4`,
   as on the base commit. One more gives the same history his approval of `a2` and an approved
   change of the criteria before the proposal at `a4`: his approval ends, no read is carried,
   and `merge.authority` does not let the merge agent's merge go. One case in
   `tests/unit/board/duties/test_merge_after_clean_rebase.py` holds criterion 1, steps 4 and 5:
   his approval of a tip that no review covers, whose merge agent's read is a `call`, a clean
   rebase, and the board server's merge with no fresh read (question 3 of the talk). The
   module docstrings of `carry.py`, `proposal_carry.py`, `merge_approval.py` and `world.py` say the
   new carry. Serves criteria 1, 2 and 3.
2. **The two items leave, and the design text says the new carry.** `git rm` the two backlog
   items; the rows "Standing merge" and "Merge read carry, clean rebase" of
   `docs/plans/2026-11-25-lem-built-again/landing.md` say that a clean rebase of the tip he
   approved carries his approval and the read, judged by git's merge of that tip onto the new
   base. One new backlog item, in the recipe's format, names the case of question 3 of the
   talk that this change leaves: his approval after two unusable answers of the merge agent
   (`merge_said.unrecorded`), then a clean rebase; `carry.latest` carries no read without a
   verdict, so a fresh read runs (`phases.opened`, `merging.proposed_wait`), against his ruling
   that no fresh read runs for his merge. Serves criterion 4.

## Plan talk

**Who argued the plan.** The reviewer: Codex, GPT 6.2 Sol, high (its pane's status line), the
seat `codex/gpt-6.2-sol:high` of `.lem/settings.toml`, the only reviewer that sat. The defender:
Claude Code, Opus 5.5, high (its pane's status line). Two families. Eight turns, against a bound
of 18.

**The list**, as the reviewer gave it:

1. **What limits the new carry to the owner's merge?** The plan put the new proof in
   `carry.proposed_carries`, which `carry.read_carries` calls for every task, so a `merge` read of
   a green tip with no approval of his would carry over two clean rebases with no fresh read.
   Repaired at `0ac9eba2c`: the proof counts only while his approval on record is of the tip
   proposed before. The reviewer: holds, at the cause. A `merge` read carried under that gate
   outlives his approval when an approved criteria change ends it at the same proposal
   (`proposal_carry.judged` takes the read before `merge_approval.judgment` ends the approval;
   `propose_made.carried` keeps it; `merge.authority` sees the new contract). The defender's
   refutation: main carries the same verdict over a criteria change after one rebase, since
   `carry.py` has no criteria test, and the task puts the merge agent's own carry out of the
   change. The reviewer: holds, since the new proof reaches a history where `carry.source` gives
   nothing. **A design choice**, decided after the talk (the decision below in "Decisions").
2. **Is one equal tree enough evidence?** It keeps a hand resolution of the same tree, and it ends
   an approval over clean rebases when git's one merge meets a rename it cannot see. Repaired at
   `67b45e2c4`: decision 1 says both cases. **Settled**: the owner approved this git test in the
   criteria's "How it works" (digest `42916c645292`), and his ruling "The approval stands through a
   moved base and a conflict" keeps the hand resolution. Settled by the two, not checked by the
   review. Its point on the merge read after his approval ends is question 1's.
3. **How does criterion 1 reach the board's merge?** No case reached the board, and a read with
   no verdict carries nothing. Repaired at `f37ee3680`: a case in
   `tests/unit/board/duties/test_merge_after_clean_rebase.py`, and the unusable-read history out of
   the change, filed by Task 2. **Settled**: the backlog item
   `the-merge-question-on-a-moved-base-gives-the-base-sentence-as-the-reason.md` records the real
   `call` of pull request 192. Settled by the two, not checked by the review.
4. **Why is the merge-tree in `world.gather`?** Each step's gather would run it, and a missing
   object raises `Unanswered`. Repaired at `117a0df52`: it runs only where his approval is of the
   tip proposed before, the tip moved and holds origin's base. The reviewer: holds, layer over
   decision 4. The defender's refutation: `base_seen.seen` runs none when the tip holds the base,
   so a gather runs one merge-tree as before the rebase, and the branch's reflog keeps the old tip.
   The reviewer: holds, since the steps before the proposal still pay it, and the reflog gives no
   guarantee after a cut push. **A design choice**, decided after the talk (the decision below in
   "Decisions").

**Mechanisms the repairs added.**

- The gate of question 1, on his approval of the tip proposed before: it changes decision 2
  (`root`), and it sits on `task.md`'s out-of-scope line and his ruling that no fresh read runs
  for his merge. The reviewer: at the cause.
- The gate of question 4, on where the merge-tree runs: a layer over decision 4 ("No new record
  field", the two-release rule of `AGENTS.md`). The reviewer: layer over decision 4.

Raised, not argued: none. Additions refused as unpriced: none.

**What changed in the plan.** Task 1: the proof counts only for his approval (question 1); the
merge-tree runs only where it can count (question 4); a unit case with no approval and two
rebases, and a board case for criterion 1, steps 4 and 5 (questions 1 and 3). Task 2: one backlog
item for the unusable-read history (question 3). Decision 1 says the hand resolution and the
rename (question 2). Decision 2 is his approval's only (question 1). A new section, "Out of the
change" (question 3).

Agreement carries no authority: the review before the pull request reads each settled position
as a claim.

## Decisions

- **The carry is judged from the tip proposed before, not from a chain of `Based` records.** Only
  the newest `Based` is on record, so a chain over two rebases (the second item) needs history Lem
  does not keep. git's merge of the approved tip onto the base now against the tree now answers
  one rebase and many alike, and it is the same test the review's carry already uses
  (`rebased.carried`). Rests on: `carry.source`, `base.judged` and `base_after.after` as read on
  2026-12-06 at `1535c5d9c`. The test reads the tree, not the way the rebase made it (question 2
  of the talk):
  - A builder's hand resolution whose tree is git's merge of his tip onto the base now keeps his
    approval. The tree that merges is then the tree his approved tip merges to on that base, and
    his ruling "The approval stands through a moved base and a conflict" (2026-11-25, 2026-11-30,
    2026-12-01) keeps it through a conflict. A resolution with any other tree ends it
    (criterion 3).
  - A history where each rebase was clean but git's one merge of his tip onto the base now
    conflicts or differs (a rename on the base, then a rewrite of the renamed file below git's
    rename threshold) ends his approval with the reason `merge_approval_why.uncarried` gives, as
    today. The test can end an approval
    that a chain of rebases would keep, never keep one whose tree differs. Criterion 2's history
    is plain clean rebases, which the test keeps.
- **The new carry is his approval's only, and the merge agent's read carries with it.** The fact
  counts in `proposed_carries` only while his approval on record is of the tip proposed before.
  `read_carries` calls `proposed_carries`, and his ruling "A merge that is the owner's stays his
  when origin's base moves: his row and his Inbox question stay, and no fresh read of the merge
  agent runs for it" (2026-12-03, 2026-12-05) wants no fresh read for his merge. A merge that is
  the merge agent's keeps today's carry of its read, which the task puts out of the change ("The
  merge agent's own carry of a review onto a new base, apart from his approval", `task.md`), so
  its `merge` verdict reaches no tip over a rebase it did not reach before. A read carries only
  with its real verdict, so a `call` stays a call.
- **The read carries by the new proof only while his approval still stands after the new
  proposal** (question 1 of the talk, decision 5 of the task, by the gate: checkable, from
  `task.md`'s out-of-scope line). The options were a carry whenever his approval on record was of
  the tip proposed before, also when the same proposal ends it (for a changed contract), and a
  carry only while it still stands. Once his approval ends, the merge is the merge agent's, and
  the first option would carry its verdict over rebases that main does not carry it over.
- **The review's own carry (`based.carried`, `review_cover`) does not change.** The tip that no
  review covers stays not green for that reason; only his approval of it, which already accepted
  that reason, carries. Logged as decision 1 of the task.
- **No new record field.** The fact is gathered fresh by the propose step before each proposal,
  so no record changes form and the two-release rule is not reached.
- **Only the propose step runs the new merge-tree** (question 4 of the talk, decision 4 of the
  task, by the gate: cheap). The options were `world.gather` under the same limit, which each step
  before the proposal pays and which a missing object stops, and the propose step's own `Facts`.
  The pick runs it at the one step that reads it.

## Out of the change

- **His approval over a read with no verdict.** After two unusable answers the read has no
  verdict, and the row "Merge read carry, clean rebase" of `landing.md` carries no such read. So
  a fresh read runs after the rebase, and the board waits for it. Main does the same today over a
  review's carry. Criterion 1's case has a real read, a `call`. Task 2 files the case as an item
  (question 3 of the talk).

## What it will not verify

- A live rebase on GitHub with the board server's merge: the unit cases and the git case hold the
  rule, and the next real approval through a rebase is its live test.
