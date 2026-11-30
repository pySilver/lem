# After a merge, the board server wakes the next task of the merge line

careful: yes, because the wake starts the rebase, the checks and the merge on a standing approval of the owner with nobody watching, which reaches "Lem changes a developer's repository without his word: a merge" and "The landing lets through a change that should not land".

## Acceptance criteria

Size: full, because the board server's merge duty gets two new wakes, and the task's session gets a new answer to one of them.

1. When the task at the front of the merge line merges, a pull request that the owner approved and that is now first in line gets one wake of its session for the new base, also when its session already answered the wake of its refusal.
   1. The owner approves pull request 123. Lem refuses the merge because the base moved, and his approval stands.
   2. The board server wakes the session of pull request 123 for the refusal. Its session sees that task A holds the front, and waits.
   3. Task A merges.
   4. The board server wakes the session of pull request 123 once, and its session rebases it and runs the checks on the new base.
2. When the task at the front merges and no task holds the front, a task whose merge agent said merge on the old base gets one wake of its session for the new base, so that its session starts the merge agent's read of that base.
   1. The merge agent says merge for pull request 122 on base B1. Task A holds the front, and the merge of pull request 122 waits.
   2. Task A merges. The base is now B2, and no read of the merge agent covers pull request 122 on B2.
   3. The board server wakes the session of pull request 122 once.
   4. Its session starts the merge agent's read of pull request 122 on B2.
3. A task gets one wake for one base: the board server's next looks at the same base send no second wake, and a merge that moves the base again wakes the task once more.
4. A task whose next step is not its session's gets no wake when the task at the front merges: pull request 124, which waits behind another approval that holds the front, and pull request 125, whose merge agent's read calls the owner, each get no wake.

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

1. **The board server's two wakes.** The merge duty wakes the session of the approval that stands and holds the front, once for each base, also when a refusal is kept and its session answered the refusal's wake before; and, while the base is at rest (no task holds the front and no merge call of any task is open: decision 2), the session of each open task whose merge waits for the merge agent's read (`merging.merge_wait` gives `reads`: no settled read of the proposed tip covers the tree of origin's base now, `mergeread.latest(landing, tree)`), while the newest settled read of that tip on any base (`mergeread.latest(landing)`) says merge and the landing rules give its merge to the merge agent (`merging.owner_reason` is None), once for each base. The wake reads the step that is due and adds no lookup of its own: a base that moved to the same tree is still covered, so the server merges the task with no wake, and a task whose newest read calls the owner gets no wake whatever an older read said. A task whose next step is the owner's, or that waits behind the front, gets no wake. Serves criteria 1, 2 (the wake), 3 and 4. One duty sends each wake of an approval that stands: `conflict.refused` leaves a refusal of the proposed tip whose owner's approval stands (`merge_standing.standing_of`) to the merge duty, which wakes it once for each tip and base while it holds the front, the first base after the refusal too; the conflict duty keeps the merge agent's refused merge and its `conflict` wake. So a refusal and a wake in the same second (`wakes.since` needs a later moment, and a moment is whole seconds) cannot bring a second wake from the other duty. Files: `src/lem/board/duties/merge.py`, `src/lem/board/duties/conflict.py` (`refused`), and for the once of decision 3 `src/lem/app/sessions/acts.py`, `src/lem/app/sessions/waking.py` and `src/lem/board/duties/wakes.py`; the cases, with one of an act of the old form, in `tests/unit/board/duties/test_wakes.py` or `tests/unit/board/duties/test_merge.py`.
2. **The session's answer to that wake.** On a `refused` wake with no refusal on record, the session runs `lem land next SLUG` and takes the step it names as steps 7 and 8 say for that step, the merge agent's read of step 7 too; a `lem land merge SLUG --by merger` that it names is the board server's merge (step 7), so the session runs no merge, says in one line that the server merges it, and waits for the wake-up (a read of the new base may already be on record when the session takes the mail); the `--by merger` bullet of step 7 says that a merge the front refused keeps nothing, and that the board server wakes the session for a new read when the base moved and is at rest (decision 2). Serves criterion 2 (the session's step). Files: `skills/lem/prompts/session.md` ("A wake-up"), `skills/lem/stages/land.md` (step 7, and the line of step 8 on the wake at the front); check `docs/merge.md`, "The merge line", against the change and correct only what the change makes false.

## Decisions of the plan

- **The new wake uses the reason `refused`, and adds no reason.** A new value in the session's acts (`session-acts.jsonl`, `WakeWhy`) is a record the release before cannot read, which the two-release rule forbids in one release. The board server does not try the merge of another task while one holds the front (`merge_order.ordered`), so no refusal is on record for case 2; `refused` is the reason whose answer with no refusal on record is already "run `lem land next SLUG` and take what it names" (`skills/lem/prompts/session.md`, "A wake-up"), which task 2 widens to the merge agent's read.
- **The wake for a new read comes only while the base is at rest: no task holds the front, and no merge call of any task is open, one this server runs (`duty.kept.running()`) or a merge intent on a task's record (`landing.intent`).** A read made while another approval holds the front, or while another task's merge call is on its way to GitHub, goes stale when that merge moves the base: one agent's run for nothing. The front alone does not say it: the holder's intent takes it out of the front (`merge_front.waits`) before GitHub answers. This rests on the planner's choice to spend no merge agent's run on a base about to move, not on a criterion. When the front ends with no merge, the base does not move, and the read the merge agent made stays good, so the board server merges the task with no wake.
- **"Once for each base" is kept in the task's session acts (`session-acts.jsonl`), not in the board server's memory, so that a restarted server sends no second wake for a base (criterion 3).** The `Wake` act (`src/lem/app/sessions/acts.py`) gets a new key, `base`, beside `head`, and the `Open` act that a wake writes when no session lives (`waking.opened`) gets `head` and `base` too; `waking.wake` takes the base and writes it. The merge duty sends neither wake when an act of the task for `refused` names the same proposed tip and the same base. The stale-approval wake that case 1 extends (`merge.wake_stale`, the key `("recheck", slug, tip, base)` in `duty.kept.done`) moves to the same check, and its memory key goes. The two-release rule allows it: each is a new key beside the old ones, with a default of none; the release before reads the acts with msgspec's default, which skips a key it does not know (`app/sessions/log.py`, `read`; `Tagged` forbids no unknown field); the test reads an act of the old form and finds each old key in one the new code writes. Task 1 files: `src/lem/app/sessions/acts.py`, `src/lem/app/sessions/waking.py`, `src/lem/board/duties/wakes.py`.
- **Each such task is woken, not only the first in the order of the merges.** The ask says each; the board server still merges one at a time.

## What it will not verify

A live merge line on GitHub. The unit cases of the merge duty hold the wakes; the next merge line of this repository with two open tasks shows the whole flow.
