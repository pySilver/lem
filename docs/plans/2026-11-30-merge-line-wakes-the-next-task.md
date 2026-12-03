# After a merge, the board server wakes the next task of the merge line

> **Changed later.** `wakes.since` now counts a wake at the moment it is given too, and a wake
> for a record (a refusal, a proposal, a wait in the queue) is on record at that record's moment
> or later (`waking.Aim.at`), so a refusal and its wake in the same second, or a refusal written
> after the tick began, bring no second wake (task `late-wake-is-sent-once`, 2026-12-03). The
> sentences below that say `wakes.since` needs a later moment are of this plan's day.

careful: yes, because the wake starts the rebase, the checks and the merge on a standing approval of the owner with nobody watching, which reaches "Lem changes a developer's repository without his word: a merge" and "The landing lets through a change that should not land".

## Acceptance criteria

Size: full, because the board server's merge duty gets two new wakes, and the task's session gets a new answer to one of them.

1. When the task at the front of the merge line merges, a pull request that the owner approved and that is now first in line gets one wake of its session for the new base, also when its session already answered the wake of its refusal.
   1. The owner approves pull request 123. Lem refuses the merge because the base moved, and his approval stands.
   2. The board server wakes the session of pull request 123 for the refusal. Its session sees that task A holds the front, and waits.
   3. Task A merges.
   4. The board server wakes the session of pull request 123 once, and its session rebases it and runs the checks on the new base.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/duties/test_merge.py::test_an_approval_that_stands_is_woken_once_for_each_base_it_holds_the_front_on` in `tests/unit/board/duties/test_merge.py`, `tests/unit/board/duties/world.py`, `tests/unit/owner/looked.py`, `tests/unit/sessions/world.py`, `tests/fakes/records.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/duties/test_merge.py::test_one_duty_wakes_an_approval_that_stands_in_the_second_of_its_refusal` in `tests/unit/board/duties/test_merge.py`, `tests/unit/board/duties/world.py`, `tests/unit/owner/looked.py`, `tests/unit/sessions/world.py`, `tests/fakes/records.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/duties/test_merge.py::test_a_read_wake_for_a_base_leaves_the_wake_of_a_later_approval_for_that_base` in `tests/unit/board/duties/test_merge.py`, `tests/unit/board/duties/world.py`, `tests/unit/owner/looked.py`, `tests/unit/sessions/world.py`, `tests/fakes/records.py`
2. When the task at the front merges and no task holds the front, a task whose merge agent said merge on the old base gets one wake of its session for the new base, so that its session starts the merge agent's read of that base.
   1. The merge agent says merge for pull request 122 on base B1. Task A holds the front, and the merge of pull request 122 waits.
   2. Task A merges. The base is now B2, and no read of the merge agent covers pull request 122 on B2.
   3. The board server wakes the session of pull request 122 once.
   4. Its session starts the merge agent's read of pull request 122 on B2.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/duties/test_merge.py::test_a_read_that_said_merge_on_an_older_base_wakes_its_session_once_the_base_rests` in `tests/unit/board/duties/test_merge.py`, `tests/unit/board/duties/world.py`, `tests/unit/owner/looked.py`, `tests/unit/sessions/world.py`, `tests/fakes/records.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/duties/test_merge.py::test_no_read_wake_goes_while_a_merge_call_is_on_its_way_to_github` in `tests/unit/board/duties/test_merge.py`, `tests/unit/board/duties/world.py`, `tests/unit/owner/looked.py`, `tests/unit/sessions/world.py`, `tests/fakes/records.py`
3. A task gets one wake for one base: the board server's next looks at the same base send no second wake, and a merge that moves the base again wakes the task once more.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/duties/test_merge.py::test_an_approval_that_stands_is_woken_once_for_each_base_it_holds_the_front_on` in `tests/unit/board/duties/test_merge.py`, `tests/unit/board/duties/world.py`, `tests/unit/owner/looked.py`, `tests/unit/sessions/world.py`, `tests/fakes/records.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/duties/test_merge.py::test_a_read_that_said_merge_on_an_older_base_wakes_its_session_once_the_base_rests` in `tests/unit/board/duties/test_merge.py`, `tests/unit/board/duties/world.py`, `tests/unit/owner/looked.py`, `tests/unit/sessions/world.py`, `tests/fakes/records.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/duties/test_merge.py::test_a_wake_act_of_the_old_form_is_read_and_the_new_act_keeps_each_of_its_keys` in `tests/unit/board/duties/test_merge.py`, `tests/unit/board/duties/world.py`, `tests/unit/owner/looked.py`, `tests/unit/sessions/world.py`, `tests/fakes/records.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/duties/test_merge.py::test_an_approval_written_after_the_moment_of_the_tick_is_woken_once` in `tests/unit/board/duties/test_merge.py`, `tests/unit/board/duties/world.py`, `tests/unit/owner/looked.py`, `tests/unit/sessions/world.py`, `tests/fakes/records.py`
4. A task whose next step is not its session's gets no wake when the task at the front merges: pull request 124, which waits behind another approval that holds the front, and pull request 125, whose merge agent's read calls the owner, each get no wake.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/duties/test_merge.py::test_a_task_behind_the_front_or_whose_newest_read_calls_the_owner_gets_no_wake` in `tests/unit/board/duties/test_merge.py`, `tests/unit/board/duties/world.py`, `tests/unit/owner/looked.py`, `tests/unit/sessions/world.py`, `tests/fakes/records.py`

## How it works

When the board server looks at the merge line after a merge, it chooses which session to wake.

```mermaid
flowchart TD
  A["A task at the front merges, and the base moves"] --> B{"Which task holds the front now?"}
  B -->|"an approval of the owner that stands"| C["Wake that task's session once for the new base"]
  C --> D["Its session rebases and runs the checks, and the board server merges it"]
  B -->|"no task, and no merge call is open"| E{"Did the merge agent say merge for this task on an older base?"}
  E -->|"yes"| F["Wake its session once for the new base"]
  F --> G["Its session starts the merge agent's read of the new base"]
  E -->|"no"| H["No wake: the task waits as it is"]
  B -->|"another task"| H
```

## Tasks

1. **The board server's two wakes.** The merge duty wakes the session of the approval that stands and holds the front, once for each base, also when a refusal is kept and its session answered the refusal's wake before; and, while the base is at rest (no task holds the front and no merge call of any task is open: decision 2), the session of each open task whose merge waits for the merge agent's read (`merging.merge_wait` gives `reads`: no settled read of the proposed tip covers the tree of origin's base now, `mergeread.latest(landing, tree)`), while the newest settled read of that tip on any base (`mergeread.latest(landing)`) says merge, the landing rules give its merge to the merge agent (`merging.owner_reason` is None), and the task has no hold (`record.task.hold` is None: a park, a block such as a merge seat that failed, a breaker, a release two back or a question to the owner are each his to lift, criterion 4), once for each base. The wake reads the step that is due and adds no lookup of its own: a base that moved to the same tree is still covered, so the server merges the task with no wake, and a task whose newest read calls the owner gets no wake whatever an older read said. A task whose next step is the owner's, or that waits behind the front, gets no wake. Serves criteria 1, 2 (the wake), 3 and 4. One duty sends each wake of an approval that stands: `conflict.refused` leaves a refusal of the proposed tip whose owner's approval stands (`merge_standing.standing_of`) to the merge duty, which wakes it once for each tip and base while it holds the front, the first base after the refusal too; the conflict duty keeps the merge agent's refused merge and its `conflict` wake. So a refusal and a wake in the same second (`wakes.since` needs a later moment, and a moment is whole seconds) cannot bring a second wake from the other duty. Files: `src/lem/board/duties/merge.py`, `src/lem/board/duties/conflict.py` (`refused`), and for the once of decision 3 `src/lem/app/sessions/acts.py`, `src/lem/app/sessions/waking.py` and `src/lem/board/duties/wakes.py`; the cases, with one of an act of the old form, in `tests/unit/board/duties/test_wakes.py` or `tests/unit/board/duties/test_merge.py`.
2. **The session's answer to that wake.** On a `refused` wake with no refusal on record, the session runs `lem land next SLUG` and takes the step it names as steps 7 and 8 say for that step, the merge agent's read of step 7 too; a `lem land merge SLUG --by merger` that it names is the board server's merge (step 7), so the session runs no merge, says in one line that the server merges it, and waits for the wake-up (a read of the new base may already be on record when the session takes the mail); the `--by merger` bullet of step 7 says that a merge the front refused keeps nothing, and that the board server wakes the session for a new read when the base moved and is at rest (decision 2). Serves criterion 2 (the session's step). Files: `skills/lem/prompts/session.md` ("A wake-up"), `skills/lem/stages/land.md` (step 7, and the line of step 8 on the wake at the front); check `docs/merge.md`, "The merge line", against the change and correct only what the change makes false.

## Decisions of the plan

- **The new wake uses the reason `refused`, and adds no reason.** A new value in the session's acts (`session-acts.jsonl`, `WakeWhy`) is a record the release before cannot read, which the two-release rule forbids in one release. The board server does not try the merge of another task while one holds the front (`merge_order.ordered`), so no refusal is on record for case 2; `refused` is the reason whose answer with no refusal on record is already "run `lem land next SLUG` and take what it names" (`skills/lem/prompts/session.md`, "A wake-up"), which task 2 widens to the merge agent's read.
- **The wake for a new read comes only while the base is at rest: no task holds the front, and no merge call of any task is open, one this server runs (`duty.kept.running()`) or a merge intent on a task's record (`landing.intent`).** A read made while another approval holds the front, or while another task's merge call is on its way to GitHub, goes stale when that merge moves the base: one agent's run for nothing. The front alone does not say it: the holder's intent takes it out of the front (`merge_front.waits`) before GitHub answers. This rests on the planner's choice to spend no merge agent's run on a base about to move, not on a criterion. When the front ends with no merge, the base does not move, and the read the merge agent made stays good, so the board server merges the task with no wake.
- **"Once for each base" is kept in the task's session acts (`session-acts.jsonl`), not in the board server's memory, so that a restarted server sends no second wake for a base (criterion 3).** The `Wake` act (`src/lem/app/sessions/acts.py`) gets a new key, `base`, beside `head`; when no session lives, the wake opens one (`waking.opened`) and writes a `Wake` act with `head` and `base` beside its `Open` act, which keeps its form; `waking.sent` takes the base and writes it. The merge duty sends neither wake when an act of the task for `refused` names the same proposed tip and the same base; for the wake of an approval that stands, only an act at the moment of the owner's approval (`Standing.at`) or after counts, since a read wake for the same tip and base before it was not for his approval. The stale-approval wake that case 1 extends (`merge.wake_stale`, the key `("recheck", slug, tip, base)` in `duty.kept.done`) moves to the same check, and its memory key goes. The two-release rule allows it: the new key goes beside the old ones, with a default of none; the release before reads the acts with msgspec's default, which skips a key it does not know (`app/sessions/log.py`, `read`; `Tagged` forbids no unknown field); the test reads an act of the old form and finds each old key in one the new code writes. Task 1 files: `src/lem/app/sessions/acts.py`, `src/lem/app/sessions/waking.py`, `src/lem/board/duties/wakes.py`.

## The bar

- tests/unit/board/duties/test_wakes.py: the case of the conflict duty's `refused` wake for an approval that stands (once at the front, none behind it, once more when it holds the front) asserted a wake that Task 1 moves to the merge duty, so the case now asserts that the conflict duty sends no such wake; the moved wakes are held in `tests/unit/board/duties/test_merge.py` by `test_an_approval_that_stands_is_woken_once_for_each_base_it_holds_the_front_on`, `test_one_duty_wakes_an_approval_that_stands_in_the_second_of_its_refusal` and `test_a_task_behind_the_front_or_whose_newest_read_calls_the_owner_gets_no_wake`.
- **Each such task is woken, not only the first in the order of the merges.** The ask says each; the board server still merges one at a time.

## What it will not verify

A live merge line on GitHub. The unit cases of the merge duty hold the wakes; the next merge line of this repository with two open tasks shows the whole flow.

## Plan talk

Who argued the plan:

- The reviewer: Codex, model GPT 6.2 Sol, effort high, as its pane's status line showed them; the seat `codex/gpt-6.2-sol:high` from `.lem/settings.toml`. Another family than the defender.
- The defender: Claude Code, model Opus 5.5, effort high, as its pane's status line showed them.

The talk had 7 turns for 5 questions, inside the bound of 22. The reviewer's list, numbered as it came:

1. **Which steps may the session take after a `refused` wake?** (Task 2, `src/lem/app/landing/following.py`, `following`.) `lem land next` can name `lem land merge SLUG --by merger`, which step 7 gives to the board server. Repaired in 29bc5dc2: the session runs no merge, says that the server merges it, and waits. The repair held: after a turn already at work made the read, the server can lose GitHub's reply before the queued wake reaches the session; `reconcile_queue.intent_pending` then names the same command, step 8 asks the owner to check GitHub, and Task 2 still has the session say that the server merges it. Refuted once more: neither wake fires with an intent on record (`merging.merge_wait`, `merge.merger_of`), and Task 2 takes each step "as steps 7 and 8 say". It held a second time. **A design choice**: the plan's Task 2 text against the reviewer's case of a lost reply. The ladder: the gate judged it cheap (one sentence of a stage file, no record, the text differs only after a lost reply), so the kept Task 2 stands; decision 3 of the task's log.
2. **What makes a read due in Task 1?** (`src/lem/model/landing/mergeread.py`, `latest`; `src/lem/model/landing/phases.py`, `opened`.) A base move to the same tree needs no new read, and a newer call should stop a wake that an older merge verdict would send. Repaired in f5ced24f: the read wake is `merging.merge_wait` giving `reads`, the newest settled read of the tip on any base saying merge, and `merging.owner_reason` None. The repair held: a pull request that GitHub shows behind a base that needs its head current (the session's `start`, which the reviewer then accepted), and a failed merge seat, where `phases.pending` and `held_refusal` give `wait` for the owner while the board's condition still gives `reads`, so the wake goes for the owner's step. Refuted once more: the session takes what `lem land next` names. It held a second time. **A design choice**: the wake's condition from `merging.merge_wait` against one that reads the landing's due step. The ladder: the gate judged it checkable by approved criterion 4, which rules out a wake for a task with a hold that only the owner lifts; it picked the condition with "and the task has no hold", which picks the same tasks as the due step with no look at the forge, and Task 1 now says it; decision 4 of the task's log.
3. **Which duty sends the first wake for pull request 123 on B2?** (Task 1, `src/lem/board/duties/runner.py`, `DUTIES`; `conflict.refused`; `wakes.since`.) The merge duty runs before the conflict duty, a moment is whole seconds, and `wakes.since` needs a later moment, so a refusal and the new wake in the same second could bring a second wake. Repaired in de6aaf80: `conflict.refused` leaves the refusal of an approval that stands to the merge duty, which wakes it once for each tip and base while it holds the front. **Settled**, cite `src/lem/board/duties/runner.py` `DUTIES`, `src/lem/kernel/clock.py` `now`, `src/lem/board/duties/wakes.py` `since`; settled by the two, not checked by the review.
4. **What prevents a wake before the front's merge ends?** (Decision 2, `merge_front.waits`, `merge_called.called`.) The holder's merge intent takes it out of the front before GitHub answers, so a read could go to a base about to move. Repaired at the decision in 052a70bb (root): the read wake waits for a base at rest, no task at the front and no merge call open (`duty.kept.running()` or `landing.intent`). The repair held, at the cause: a lost reply leaves an intent on record and stops every read wake until the owner's check. Refuted once more: an intent with no outcome means Lem cannot know whether the base moved (`reconcile_queue.answer`). It held a second time: an intent for a task on another destination (`stable`) stops the wake of a task on `main`, which `merge_bases.Bases.for_task` reads apart. **A design choice**: decision 2 with its workspace-wide wait on any intent, against a wait on the intents of the same destination only, or no wait on an intent. The ladder: the gate judged it cheap (one predicate, no record; the front of the merge line already spans every destination), so the kept decision 2 stands; decision 5 of the task's log.
5. **How does criterion 3 apply after a restart of the board server?** (Criterion 3, decision 3, `memory.Kept.owed`.) A fresh `Kept` sends the wake for the same base again. Refuted first: the memory is not durable by design (`src/lem/board/duties/memory.py`), the cost is one turn. It held: the criterion says one wake. Repaired at the decision in 6778f926 (root): the once for a base is kept in `session-acts.jsonl`, with a new key `base` on `Wake` and `head` and `base` on `Open`, and the memory key of `wake_stale` goes; the build wrote a `Wake` act beside the `Open` act in place of new keys on `Open` (decision 3). The repair held, at the cause: `waking.wake` calls `terminal.tell` before `log.reached`, so a stop or a failed append after the delivery lets the next look wake again. **A design choice**: decision 3 kept in the session acts, against the memory key of the plan before the talk. The ladder: the gate judged it checkable by approved criterion 3 (a look after a restart is a next look, and a newer install replaces the server at once), so the kept decision 3 stands; decision 6 of the task's log.

Each mechanism a repair added, with the decision it sits on and the reviewer's word:

- The wait for a base at rest (question 4) sits on decision 2, which rests on the planner's choice only. The reviewer: holds, at the cause.
- The `base` key on the session acts (question 5) sits on decision 3, which rests on the planner's choice and criterion 3. The reviewer: holds, at the cause.
- The single sender of question 3 removes a sender and adds no mechanism. The reviewer: closed.

Raised, not argued: Task 1's read condition can also take a kept base refusal of the merge agent; with that refusal and the new wake in the same second, `merging.refused_wait` gives `reads`, and `conflict.refused` can still send the old wake (Task 1, `merging.refused_wait`, `conflict.refused`). The review before the pull request checks it as a claim.

No addition was refused as unpriced.

What changed in the plan, by question and by task:

- Task 1: the read wake's condition (question 2), the single sender of a standing approval's wake (question 3), the files and the case of an act of the old form (question 5).
- Task 2: the session runs no merge on the wake (question 1), and the wake for a new read comes when the base is at rest (question 4).
- Decisions: decision 2 now waits for a base at rest (question 4), and decision 3 keeps the once in the session acts (question 5).
- The chart: the edge "no task, and no merge call is open" (question 4).

Agreement carries no authority: the review before the pull request reads the settled position as a claim, not as a fact.
