# A merge that is the owner's stays his when origin's base moves

careful: yes, because it changes who merges an open pull request after a move of the base, which is in reach of the topic "The landing lets through a change that should not land: ... one a person should merge" and of "A decision that is the owner's is taken without him": task 1 changes `merge.authority` and the wait of the owner list.

## Acceptance criteria

Size: full, because the rule of who a proposed task waits for changes in two places that must agree (the list of what waits and `lem land next`), and the change is careful: it decides when a merge stays the owner's.

1. A merge read that called the owner stands when origin's base moves: his row in "Waits for you" and his Inbox question stay, `lem land next` names his merge, and no fresh read of the merge agent starts.
   1. Pull request 192 of serve-log-notes-problem-once is not green. The merge agent reads tip `abc` on base tree T1 and says `call`.
   2. `lem waiting` holds the row of his merge, and his Inbox asks "Merge serve-log-notes-problem-once at commit abc?".
   3. Another task merges, and origin's base moves to tree T2.
   4. `lem waiting` still holds the same row, the Inbox thread gets no "This question no longer waits for the owner" and no second question, and `lem land next serve-log-notes-problem-once` names the owner's merge, not `merge-review`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_moved_base_call.py` in `tests/unit/landing/test_moved_base_call.py`, `tests/unit/landing/moved_owner.py`
2. A merge that is the owner's by his word or his settings stays his when origin's base moves, also when the merge agent's read said `merge`.
   1. The owner said "I review this one" for pull request 193 of gift-note-in-export, or `branch.land = "owner"` is set.
   2. The merge agent reads tip `def` on base tree T1 and says `merge`. `lem waiting` holds the row of his merge.
   3. Another task merges, and origin's base moves to tree T2.
   4. `lem waiting` still holds the same row and his Inbox question stays, as in criterion 1.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_moved_base_owners_word.py` in `tests/unit/landing/test_moved_base_owners_word.py`, `tests/unit/landing/moved_owner.py`
3. The owner's merge of such a tip on the moved base rebases the task onto the new base and runs the checks before it merges: his "merge" for pull request 192 on tree T2 merges only after the checks pass on the task rebased onto T2.
   - no test: the change keeps behavior the base has: the owner's merge on a moved base already takes the rebase and the checks of `merge_recheck` before it merges (`merge_evidence.base_side` with his approval), so no test fails on the base for it; the suite holds it, with `tests/unit/landing/test_moved_base_call.py` `test_his_merge_of_a_kept_call_on_the_moved_base_rechecks_before_it_merges`
4. A merge that was the merge agent's still takes a fresh read when origin's base moves, as today: pull request 194 is green, its read on T1 says `merge`, nothing makes the merge the owner's, and after the move to T2 the task's session is woken once for a read on T2.
   - no test: the change keeps behavior the base has, as the criterion's "as today" says: the read wake of a merge that is the merge agent's passes on the base too; the suite holds it, with `tests/unit/board/duties/test_merge.py` `test_a_merge_of_the_merge_agents_takes_one_read_wake_when_the_base_moves`
5. A merge that two unusable replies of the merge agent gave to the owner stays his when origin's base moves, as a read that says `call` does.
   1. The merge agent answers twice for tip `ghi` of pull request 195 on base tree T1, and Lem cannot record either answer.
   2. `lem waiting` holds the row of the owner's merge.
   3. Origin's base moves to tree T2.
   4. `lem waiting` still holds the same row and his Inbox question stays, and `lem land next` names his merge.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_moved_base_unusable.py` in `tests/unit/landing/test_moved_base_unusable.py`, `tests/unit/landing/moved_owner.py`
6. A call for a gap that a builder closes in a careful change does not wait for nobody when origin's base moves: the task's session is woken once for that tip and that base.
   1. Pull request 196 is a careful change. The merge agent reads tip `jkl` on base tree T1 and calls for a missing test that a builder can add.
   2. That step is the session's, so `lem waiting` holds no row of the owner's merge.
   3. Origin's base moves to tree T2.
   4. The board's server wakes the task's session once for tip `jkl` on T2, and the wake is on the record.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/duties/test_merge.py` in `tests/unit/board/duties/test_merge.py`
7. An earlier read that called the owner keeps the merge his: for a green pull request whose read on T1 said `call`, no later read of the merge agent, on T2 or any other base, gives the merge of that tip to the merge agent.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_earlier_call.py` in `tests/unit/landing/test_earlier_call.py`, `tests/unit/landing/moved_owner.py`
8. A move of origin's base that makes the pull request conflicting takes the conflict's own path: the task's session is woken for the conflict, and the owner's Inbox gets the conflict's note in place of the merge question. Criteria 1, 2 and 5 hold for a move that brings no conflict.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/duties/test_merge.py tests/unit/addons/outside/test_inbox.py` in `tests/unit/board/duties/test_merge.py`, `tests/unit/addons/outside/test_inbox.py`

## How it works

```mermaid
flowchart TD
  A["Origin's base moves under an open pull request"] --> X{"Is the pull request now conflicting?"}
  X -->|"yes"| Y["The session is woken for the conflict, and the Inbox gets its note"]
  X -->|"no"| B{"Was its merge the owner's on the old base?"}
  B -->|"yes: a call, two unusable replies, his I review this one, or branch.land owner"| C["His row and his Inbox question stay"]
  C --> D["His merge rebases and runs the checks, then merges"]
  B -->|"no: a call for a gap that a builder closes"| G["The session is woken once for that tip and base"]
  B -->|"no: the read said merge and the merge was the agent's"| E["The session is woken once for a fresh read"]
```

Today one test decides every case after a move: "no settled read of this tip covers the base tree
as it is now" gives `reads` in the owner list (`merging.proposed_wait`) and `merge-review` in
`lem land next` (`phases.opened`), whatever the newest read said. The plan puts one rule in front of
that test, in one place, and every reader of "the read that counts" asks that place.

**The kept read.** The newest settled read of the proposed tip (`mergeread.latest(landing)`, of
any base) is *kept* on a base tree it does not cover when no read of the tip says another round and
either:

- its verdict is not `merge`: a `call` (with or without a gap), or the second answer that could not
  be recorded on a base that did not move (`verdict` None, `attempts >= TRIES`); or
- the landing rules make the merge the owner's with no verdict (`merge.authority(..., verdict=False)`
  is not None: not green, "I review this one", `branch.land = "owner"`, a feature, criteria moved,
  no careful call).

A read the merge agent made on a moved base with two unusable answers says another round
(`base_call == ROUND`), so it is never kept: the new round answers it, as today.

**The read that counts** on a base tree is the read that covers it (`latest(landing, tree)`), else
the kept read. Each place below that today takes `latest(landing, tree)` to decide whose step it is,
or to show the owner the review he answers, takes the read that counts instead.

**An earlier call.** `merge.authority` gets one more reason, which holds with or without
`verdict`: it goes among the reasons that need no verdict, after the settings' reason and before
`CALLS`. Its text says that an earlier read of the merge agent of this tip called the owner.
`mergeread.called(landing, *, careful)` finds that read: a settled read of the proposed tip
before the last settled read of that tip, not one that says another round, whose verdict is not
`merge`, and not a call that names a gap in a change that was careful when the read was made
while the task has no gap round (`careful` is `merge_careful.without_word(record)`, careful for a
reason other than the owner's word, or the read's `owner_careful`; `landing.gap_round` is None),
since only that call
is the session's (`merge_gap.due`, `merge_gap.session_step`). A gap call after the round counts:
the round's tip held by `merge_gap.HELD` and a second gap on the builder's new tip both keep the
merge the owner's (decision 1 of the task, by the gate).
It counts a read made before the owner's careful word too: his careful word asks a fresh read
before a `merge` counts, and it never makes an earlier call count less, so a gap call made before
his word, in a change that was not careful then, counts as his call (review 1, finding 3). A gap call that went to
its gap round is held by `merge_gap.HELD` as today.

Since the reason needs no verdict, `owner_reason` (`authority` with `verdict=False`) gives it, and
so do the owner list, the Inbox (`merging.calling`), the merge agent's brief
(`app/landing/merge_facts.py`, `owner_merges`), the read wake (`merge_wakes.reads`) and the merge
under its lock: a later read that says `merge`, on any base, gives the merge of that tip to nobody
but him (criterion 7). That later read is then kept too, as a read whose merge the rules make the
owner's: when the base moves once more, from T2 to T3, his row and his Inbox question stay with no
new read.

## How it holds the load

Up to four tasks at a time, and another task merges about each 20 minutes. A kept read starts no
agent run: the owner's row and his Inbox question stay, and only his merge starts work (the rebase
and the checks of `merge_recheck`, as today). The one new wake (criterion 6) goes once for each tip
and base, through the same `wakes.for_base` record as the read wake, so a base that moves three
times while the gap waits gives at most three wakes, each one `lem land next` and one line in the
session.

## Tasks

1. **The kept read, in the model, and every reader of whose step it is** (criteria 1, 2, 3, 5, 7).
   - `src/lem/model/landing/mergeread.py`: `kept(landing, tree, *, owners: bool)` and
     `called(landing, *, careful: bool)` as "How it works" says, and the module docstring's rule of what covers a
     moved base says the kept read beside it.
   - `src/lem/model/landing/merge.py`: the new reason in `authority`, among the reasons that need
     no verdict, before `CALLS` ("An earlier call"); in `due`, the read of the `CALLS` branch is
     the read that counts.
   - `src/lem/model/landing/phases.py` `opened`: `merge-review` only when no read counts.
   - `src/lem/model/owner/merging.py`: one function for the read that counts on a look (owners from
     `owner_reason`), used by `proposed_wait`, `calling`, `gap_of_session` and
     `calls_after_base_refusal` (the route of `refused_wait` after Lem's refusal for the base);
     the module docstring. `gap_of_session` is False while the owner's approval stands
     (`merge_approval.stands`), as `merge.due` asks the approval before the gap: his word beside
     a kept gap on a moved base is his merge, whose recheck `lem land next` names (`start`, by
     `merge_front.resumes`), so `owner/due.gap` and the panel's head (`heads.moving`) say that
     recheck too.
   - `src/lem/app/owner/read_order.py` `after_refusal`: the read that counts, so a call with no
     verdict after a base refusal keeps the owner's row when the base moves once more.
   - `src/lem/model/owner/due.py` `gap`, `src/lem/app/landing/gap.py` `opened`,
     `src/lem/app/landing/merge_word.py` `building`: the read that counts, so a gap kept through a
     move can still be opened and waited on.
   - `src/lem/board/views/panel/review.py` and `src/lem/app/owner/briefs.py` (the `merge_review`
     entry): the read that counts, so the panel and the owner's brief show the review that his row
     asks about.
   - Tests: unit cases in `tests/unit/landing/` and `tests/unit/owner/` (or where the existing cases
     of `merging` and `phases` live) for each case of criteria 1, 2, 5 and 7, each with a record of
     today's form (no new key). For criterion 7: a plain `call` on T1 and a `merge` on T2 for
     the same green tip give the owner's row in `merging.proposed_wait`, his question in
     `merging.calling`, `owner_merges` in the brief's facts, no read wake, and a refusal of
     `--by merger` under the lock; after a move to T3 with no new read, the same row and the same
     `review_digest`. Also a `call` on T1 made before the owner's careful word, then a `merge` on
     the same tip after it (the record of `test_careful_merger.py` `late_word`): the merge stays
     his. And a gap call on T1 in a careful change with no gap round, then a `merge` on T2: no
     earlier call counts, as today. Decision 1 (a gap call after the round counts): the record
     of `test_gap.py` `test_a_merge_read_of_the_gaps_tip_on_a_moved_base_is_his_by_the_earlier_call`
     with the base moved once more to T3 keeps the owner's row and question and asks no read;
     the record of `test_a_second_gap_on_a_moved_base_stands_when_the_base_goes_back` with a
     later `merge` read of the new tip refuses `--by merger`. For criterion 5 after a base refusal: the record of
     `tests/unit/owner/test_waiting.py`
     `test_a_refused_merge_is_his_unless_the_merge_agent_reads_the_moved_base` (`called`), with
     the base moved once more, keeps the review row and the merge row, and `lem land next` names
     his merge. The owner's word beside a kept gap on T2: `phases.due` names `start`,
     `owner/due.opened` gives the new round, not the gap, and `heads.moving` shows no gap line.
     For criterion 1, also the Inbox: `addons/inbox` gives the same
     `review_digest` for the row before and after the move, so it sends no withdrawal and no second
     question. For criterion 3: `merge.decide` on the moved base with `asked.by == "owner"` refuses
     with `merge_recheck`'s refusal (kind `base`) and the approval stands, so `proposed_wait` gives
     `relands`. The pinned cases whose reading changes: `test_gap.py`
     `test_a_base_that_goes_back_while_the_gaps_builder_works_selects_no_older_read` (the gap read
     is kept: `lem land next` names the gap's wait, the owner list gives `relands`; the merge agent
     still may not merge), and every other case the run shows red, each changed only where this
     rule decides it, with the reason in the commit.
2. **The wake of a gap kept through a move** (criteria 4, 6, 8).
   - `src/lem/board/duties/merge_wakes.py`: in `owed`, beside `reads`, a wake for an open task with
     no hold and no refusal of the tip, whose merge wait is `relands` because the read that counts
     names the session's gap (`merging.gap_of_session`), and whose read that counts was made on
     another base tree than the base as it is now. It needs no rest of the base: the gap's builder
     reads no base. Once for each tip and base (`wakes.for_base`). The module docstring.
   - `src/lem/addons/inbox/note.py` `merge_note`: for a row whose pull request GitHub shows
     conflicting (`row.conflict`) and no refusal on record, the note says that the pull request
     conflicts with its base and that the task's session resolves the conflict, in place of the
     board link alone (criterion 8: "the conflict's note").
   - Tests in `tests/unit/board/duties/test_merge.py`: criterion 6 (one wake for `jkl` on T2, on the
     record, and none on a second pass); criterion 4 (a green task whose read said `merge`, with the
     merge the agent's, still gets the read wake once after the move, as today); criterion 8 (a
     move that makes the request conflicting: the conflict duty's wake, no merge wake, and the
     Inbox replaces the owner's merge question with the conflict's note: `review_of` is None for
     the conflicting row, and the words that `payload.words_of` sends name the conflict; a unit
     case in `tests/unit/addons/inbox/` or where `merge_note` is tested). The case `pr-125`
     keeps its assert (no wake): its newest read is a call on an older base, which is now kept for
     the owner; its name and comment say so.
3. **The documents the change makes false.**
   - `docs/merge.md`: the moved base: a merge that is the owner's stays his, with his row and his
     Inbox question; a fresh read only for a merge that was the merge agent's.
   - `skills/lem/stages/land.md`: step 7 and the wake of a moved base (around the lines that say
     `merge-review` is due again on the new base), and the gap of step 7 kept through a move.
   - `docs/rulings/rulings.md`: one bullet under "The review, the pull request and the merge", beside
     the bullet of the approval that stands through a moved base: **A merge that is the owner's
     stays his when origin's base moves: his row and his Inbox question stay, and no fresh read of
     the merge agent runs for it.** (2026-12-03)
   - `docs/backlog/`: one item in the backlog recipe's format for the case of "Decisions of the
     plan" that this task leaves: a pull request that GitHub shows behind its base, whose merge is
     the owner's, gets the new round in `lem land next` and his merge row in the owner list.

## Plan talk

Who argued the plan:

- the reviewer: Codex, model GPT 6.2 Sol, effort high, as its pane's status line showed them
  (the seat `codex/gpt-6.2-sol:high` of `.lem/settings.toml`); the one reviewer that sat;
- the defender: Claude Code, model Opus 5.5, effort high, as its pane's status line showed them.

Five turns: the defender's request, the reviewer's list of six questions, the defender's answers,
the reviewer's answers, the defender's close. The turns are in `talk-turns.md` of the task
directory.

The list, as the reviewer numbered it:

1. **The earlier call reaches every reader of who merges** (`merge.authority` with
   `verdict=False`, `merging.owner_reason`, `merging.calling`, `merge_facts.py` `owner_merges`).
   Repaired in 15e7253d0: the reason needs no verdict. The reviewer then held it on the repair's
   own text (the part of 15e7253d0 that question 2 asked for): `called` leaves out every gap call
   in a careful change, also one after the task used its gap round. Case A,
   `tests/unit/landing/test_gap.py` 243-257: a round on the tip and a `merge` on T2 are held for
   the owner (`merge_gap.HELD`), and on T3 the row goes and a read is asked. Case B, 260-269: the
   second gap on the builder's new tip calls the owner, and a later `merge` on that tip goes to
   the merge agent, against criterion 7. The defender had no refutation. **Open: a design
   choice**, which step 5 of the plan stage takes to the ladder with two positions:
   - A, the plan as the talk left it: `called` leaves out every gap call in a careful change
     (cite: `merge_gap.session_step`, the gap call is the session's);
   - B: `called` leaves out a careful gap call only while the task has no gap round, when
     `merge_gap.due` gives it to the session (cite: the two cases of `test_gap.py` above, and
     criterion 7).
   The ladder's gate settled it: **B**, decision 1 of the task (`lem decisions list`), "checkable"
   by approved criterion 7 and the two cases above. B is in "An earlier call" and in Task 1's
   tests.
2. **Which earlier calls count** (a session's gap call, and a call before the owner's careful
   word; `mergeread.latest` 75-85, `test_careful_merger.py` `late_word`). Repaired in 15e7253d0:
   `called` leaves out a careful gap call and does not filter by the careful word. Settled
   ("closed, same decision as 1"), settled by the two, not checked by the review; its gap part is
   the design choice of question 1.
3. **The base refusal's route keeps the row** (`merging.refused_wait`, `calls_after_base_refusal`,
   `read_order.after_refusal`, `test_waiting.py` 326-337). Repaired in ecaa12bb2: both read the
   read that counts. Settled, settled by the two, not checked by the review.
4. **A read wake for T2 sent before a gap is on record hides the gap wake** (`merge_wakes.owed`,
   `wakes.for_base`). Refuted: the session that records the reply acts on the `next` it prints
   (`skills/lem/stages/land.md` step 7, "Act on the `next` it prints"; `merge_step.ran`), which
   names the gap. Settled, settled by the two, not checked by the review.
5. **The owner's approval beside a kept gap** (`owner/due.opened`, `heads.moving`,
   `merge_front.resumes`). Repaired in ecaa12bb2: `gap_of_session` is False while his approval
   stands. Settled, settled by the two, not checked by the review.
6. **The Inbox note of a conflict** (`addons/inbox/note.py` `merge_note`, `payload.words_of`).
   Repaired in fdfb9a315: the note names the conflict, and the test asserts the sent words.
   Settled, settled by the two, not checked by the review.

Mechanisms a repair added: `merging.gap_of_session` False while the owner's approval stands
(question 5), a layer over the decision "the kept read" (a gap call kept on a moved base, which
criterion 6 asks for), with the cite `merge.due`, which asks the approval before the gap; the
reviewer's word: "closed, layer over the kept read".

Raised after the first turn, not argued: none. Additions refused as unpriced: none.

What changed in the plan:

- "How it works", "An earlier call": the reason needs no verdict; `called(landing, *, careful)`
  and its filter (questions 1, 2); the readers that see the reason, and the T2 to T3 case.
- Task 1: the reason's place in `authority` (1); `calls_after_base_refusal` and
  `read_order.after_refusal` read the read that counts (3); `gap_of_session` and the owner's
  approval (5); the tests of criteria 5 and 7 and of the approval beside a gap (1, 2, 3, 5).
- Task 2: `note.merge_note` names the conflict, and its test (6).
- "Decisions of the plan": the earlier call's second bullet (1, 2).

## Decisions of the plan

- **One rule, in `mergeread`, that every reader asks.** The scout found the same test in
  `phases.opened` and `merging.proposed_wait`, and the grilling a third copy in the Inbox
  (`merging.calling`) and two more in the panel and the brief. A fix in one leaves the others
  disagreeing. `kept` takes `owners` as an argument, since the look and the world compute
  `authority` with no verdict each their own way (`known` against `world`), and `mergeread` may not
  import `merge`.
- **The earlier call is a reason of `authority`, not a filter of `latest`.** `latest` decides what
  covers a base, which the merge evidence, the moved-base line of a squash and the read order use;
  the call is about who merges, which is `authority`'s one job (its docstring says so). It needs
  no verdict, so every reader that asks `authority` with `verdict=False` sees it (question 1 of
  the talk). The last settled read is left out of `called`, and so is a gap call in a careful
  change while the task has no gap round, so a gap call that is the session's stays the
  session's, and one after the round keeps the merge his (decision 1); the owner's careful word does
  not filter `called`, since it asks more of a `merge` and never less of a call (question 2).
- **A pull request that GitHub shows behind its base under a rule that requires the catch-up keeps
  today's new round in `lem land next`** (`moved_base.behind`, in `phases.pending`, before the
  read test). The owner list shows his merge row for it, and his merge rebases first
  (`merge_recheck`), which is the same catch-up. Today that case shows no row and wakes nobody, so it
  is no worse; the disagreement of the two places for it is filed as an item, not fixed here.
- **The record keeps its form.** No new key on `MergeRead`, `Landing` or a wake act: the rule reads
  what the record holds today, so the two-release rule does not apply.

## What it will not verify

- The Inbox on a live phone: the unit case checks the digest that decides a withdrawal; the
  `addons/inbox` send path is not run against Plannotator.
- A real merge of another task on GitHub: the move of the base is a world with another tree, as in
  the existing landing cases.
