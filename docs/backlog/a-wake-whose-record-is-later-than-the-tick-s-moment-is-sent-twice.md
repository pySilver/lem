---
worth: later
where: src/lem/board/duties/wakes.py:since
added: 2026-12-01
---
# A wake whose record is later than the tick's moment is sent twice

The board server's duties write each wake act at `duty.now`, the moment `runner.tick` took at the
start of the tick, but they compare it with record moments that the real clock wrote, which can be
later. `board/duties/conflict.py:refused` checks `wakes.since(duty, slug, refusal.at)` and
`board/duties/queue.py:tick` checks `wakes.since(duty, slug, task.since, TURN)`. When the record
moment is later than the tick's moment, the act of the first wake is older than the record, so the
next tick finds no wake since the record and wakes the task's session again.

A scratch run on the branch `fix/merge-line-wakes-the-next-task` (review gap-read-1 of task
merge-line-wakes-the-next-task, 2026-12-01): an open task, proposed, with a base refusal of `lem`
written at HOUR+5s; `conflict.tick` at HOUR, then at HOUR+20s and HOUR+40s with the refusal kept,
sent `['refused', 'refused']`. A task queued after the landed task "first" with `since` at
HOUR+5s; `queue.tick` at HOUR, HOUR+20s and HOUR+40s sent `['queue', 'queue']`.

A likely real input, read and not run: the duties run `merge` before `conflict` in one tick, and
the server's own merge writes its refusal by `clock.now()` in `app/landing/merge_step.py:ran`. A
refusal written before `conflict.tick` runs is later than the tick's moment, so the task's session
gets two `refused` wakes for one tip and base. `origin/main` has the same `since(refusal.at)`
check.

The fix at the source is to write each wake act at the clock's real time in
`app/sessions/waking.py:sent` and `opened`. Only the merge duty's standing wake
(`board/duties/merge_wakes.py:stands`) sets `Aim.since`, so only its act is written at
`max(now, since)` in `waking.Aim.act`, which that fix would replace.
