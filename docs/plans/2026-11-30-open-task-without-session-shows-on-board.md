# An open task whose merge waits for its gone session shows on the board, and the gap round's three small defects

careful: yes, because it changes the gap round of a careful change and the facts the merge agent reads, which decide whether a person merges it ("The landing lets through a change that should not land: one a person should merge"): task 3 gives the merge agent the fact that the task used its gap round, and task 2 changes when the gap's span ends against when the new round starts.

## Acceptance criteria

Size: full, because it changes what "Waits for you" shows for an open task, the gap round's order of steps, the gap builder's brief and the merge agent's facts.

1. An open task whose next step is its own session's, while that session is gone, shows in "Waits for you" as "no session", with the button that opens a session: this holds after the merge agent said another round for the moved base, and while the builder of a gap was at work.
   1. Task `t1` is open. The merge agent reads its pull request on a moved base and says `Base: another round.`
   2. The session of `t1` closes before it starts the new round.
   3. Two minutes later, "Waits for you" shows `t1` as "no session".
   4. In the same way, careful task `t2` runs `lem land gap`, and its session closes while the builder of the gap works: "Waits for you" shows `t2` as "no session".
2. After the builder of a gap commits, the owner's list shows no merge of the tip before that commit: the session starts the new round before it ends the builder's span, and every text that tells the session the order says so.
   1. The merge agent names a gap in careful task `t2` at tip A, and a builder closes it with commit B.
   2. The session runs `lem land next`, which names `start` for the moved tip, and `lem land start`.
   3. Then the session ends the span of the builder.
   4. At no point between steps 1 and 3 does "Waits for you" show "Read the merge review" or a merge row for tip A.
3. The builder of a gap gets the review of the read that named the gap, also when the task's `merge-review.md` holds an older read: the read at tip A wrote its own review file and its record, and stopped before it wrote `merge-review.md`; `lem land gap` gives the builder that read's own file, and the builder's standing text names the brief's path, not `merge-review.md`.
4. The merge agent of a task that used its gap round is told so in its brief, and its standing text says that a gap it names then calls the owner: after the builder's commit B, the fresh merge agent's brief says the round was used, and a second gap it finds is a review written for the owner.
5. The four backlog items of this task leave `docs/backlog/` in its branch: `an-open-task-whose-merge-waits-for-its-session-after-base-another-round-gets-no.md`, `after-the-gap-s-builder-commits-the-owner-s-list-shows-the-old-tip-s-merge.md`, `the-gap-s-builder-gets-merge-review-md-not-the-read-s-own-review-file.md` and `the-merge-agent-cannot-tell-that-the-task-used-its-gap-round.md`.

## How it works

The merge of an open task waits for one of five actors (`merge_wait` in `src/lem/model/owner/merging.py`). Criterion 1 gives the "no session" row to the two waits that need the task's own session, when that session is gone.

```mermaid
flowchart TD
  A["An open task: who does its merge wait for?"] --> R{"The wait"}
  R -->|"the merge agent reads it"| S["The task's session"]
  R -->|"a new round, or the gap's builder"| S
  R -->|"the board's server merges it"| N["No session row"]
  R -->|"the owner"| O["The owner's own rows"]
  R -->|"the task at the front of the merge line"| N
  S --> G{"Is the session gone?"}
  G -->|"yes"| W["Waits for you: no session"]
  G -->|"no"| N
```

## Tasks

1. **The "no session" row for an open task that waits for its session's new round** (criterion 1, the first item of criterion 5). `needs_agent` in `src/lem/model/owner/need.py` gives true for an open task whose `merge_wait` is `relands` as for `reads`; its module docstring says so. Unit cases in the tests of `src/lem/model/owner/` (find them with `grep -rln "need\." tests/unit`): an open task after `Base: another round.` with its session gone gets the row; an open task whose gap builder's span is open, in a careful change with `careful = "agent"`, with its session gone gets the row; a live session gets none; the wait `merges` and `front` get none. The row's button must open a session (criterion 1): today `said_of` in `src/lem/board/acts/session.py` sends every task whose newest session has a stop of the guard on record, also a stop the session worked past, to `restarting.beside`, and for a task outside the guard's statuses (`building`, `ready`, `landing` with no hold: `guard_look.py`) the guard answers `status` (`guard_acts.refusal`), which `beside` turns into the refusal "The task is no longer building, ready or landing". So `restarting.beside` in `src/lem/board/acts/restarting.py` returns None for the reason `status` as for `gone`, and `said_of` then opens a fresh session (`fresh`, `--why dead`), which refuses as today when a session of the task runs; the `status` text of `NOT_OPENED` is then read by nothing, and goes. It mends the same button for the `reads` wait and for a landed or dropped task whose cleanup waits, which hit the same refusal today. A unit case in `tests/unit/board/acts/test_session.py`: an open task whose newest session is gone and carries an old stop of the guard opens a fresh session. The builder removes `docs/backlog/an-open-task-whose-merge-waits-for-its-session-after-base-another-round-gets-no.md`. Files: `src/lem/model/owner/need.py`, `src/lem/board/acts/restarting.py`, their unit tests.
2. **The gap round's order: the new round starts before the span ends** (criterion 2, the second item of criterion 5). Step 7 of `skills/lem/stages/land.md`, the bullet of `lem land gap`: when the builder replies with a commit, `lem land next SLUG` names `start`, and the session runs the new round's `start` and then ends the span `lem task span SLUG builder end --job "the close of a gap"`; with no commit, it ends the span first, and `lem land next SLUG` names the owner's wait. The two texts the app prints for that step say the same order: the `why` of the wait in `merge_gap.session_step` (`src/lem/model/landing/merge_gap.py`) and the `why` of `told` in `src/lem/app/landing/gap.py`. A unit case holds that, with the gap's span open and the worktree's tip moved past the read's tip, `phases.opened` names `start` (so the order works), and the cases that read those two texts follow the new words. The builder removes `docs/backlog/after-the-gap-s-builder-commits-the-owner-s-list-shows-the-old-tip-s-merge.md`. Files: `skills/lem/stages/land.md`, `src/lem/model/landing/merge_gap.py`, `src/lem/app/landing/gap.py`, their unit tests.
3. **The gap builder's review and the merge agent's fact of the used round** (criteria 3 and 4, the last two items of criterion 5). `gap.opened` returns `context.folder / (read.review or REVIEW)`; "The close of a gap" in `skills/lem/prompts/landing.md` names the review the brief's `paths` give, not `merge-review.md`. `Facts` in `src/lem/app/landing/merge_facts.py` gets the key `gap_used`, true when `landing.gap_round` is not None; the "Gap" bullet and the facts' list of `skills/lem/prompts/merge.md` read `gap_used` ("When `gap_used` is true, a gap you name calls the owner"), and that review for the owner says that the gap round was used, what its builder closed, and what the new gap is (the developer persona's read of criterion 4). "The close of a gap" also says that the builder's commit message names the gap it closes (the teammate persona's read of criterion 3). Unit cases: `lem land gap` on a record whose read has its own review file and whose `merge-review.md` holds an older read gives the builder the read's file; a brief of a task with a gap round says `gap_used: true`, one with none says `false`. The builder removes `docs/backlog/the-gap-s-builder-gets-merge-review-md-not-the-read-s-own-review-file.md` and `docs/backlog/the-merge-agent-cannot-tell-that-the-task-used-its-gap-round.md`. Files: `src/lem/app/landing/gap.py`, `src/lem/app/landing/merge_facts.py`, `skills/lem/prompts/landing.md`, `skills/lem/prompts/merge.md`, their unit tests.

No document of `docs/` becomes false: `docs/merge.md` says a builder closes the first gap and a second gap calls the owner, which stays true. The stage and prompt texts each task changes are in that task.

## Decisions

- Every `relands` wait is the task's session's: a new round a read asked, the owner's standing merge on a moved base, his careful word after the proposal, and the gap's builder. It rests on the docstring of `merging.py` ("`relands`: the task's session") and on `merge_wait`, `proposed_wait` and `refused_wait`, which give `relands` only for those and for a new round after Lem's refusal for a moved base. So `needs_agent` takes `relands` whole, with no case of its own for the gap.
- The fix of criterion 2 is the order of the session's steps, as the item names, and no new record or lock: `phases.opened` already names `start` for a tip that moved past the proposal before `merge.due` reads the gap, so `lem land next` names the new round while the span is still open, and while the span is open `gap_of_session` keeps the merge rows away from the owner. Not taken: `lem land start` ending the gap's span by itself, which would give `start` a second job for one path.
- The "no session" row gets no label of what the new session will do, which the developer persona asked for on criterion 1: the task's panel on the board already heads an open task that waits for its session with what it waits for ("Proposed: Lem lands it again on the moved base", and the gap's own head, in `src/lem/board/views/panel/heads.py`), and the same row serves every phase.
- The merge agent's new fact is one boolean, `gap_used`, and not the round itself: the agent needs only whether a second gap is the owner's; the round's tip and sentence are in the review it reads. A new key of the brief is no form of a record or an event, so the two-release rule does not apply.

## What it will not verify

- No journey runs a real session that dies in the gap round: criterion 1 is a rule of `need` over a look, so unit cases hold it ("a rule that takes facts and returns a result is a unit case").
- The order of steps in `land.md` has no test of its own: a stage file's test is a real task. Its app texts have tests.
