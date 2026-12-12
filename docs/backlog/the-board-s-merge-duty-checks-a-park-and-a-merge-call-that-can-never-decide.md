---
worth: no
where: src/lem/board/duties/merge.py:merger_of
added: 2026-12-11
---
# The board's merge duty checks a park and a merge call that can never decide

In `merger_of` of `src/lem/board/duties/merge.py`, the check of a `Parked` hold (in `held`) and
of `landing.intent` (in `waits`) never decides. For a parked task, or an open task with a merge
call on record, `merge_look.server_merges` returns False first: `taker.actor`
(`src/lem/model/landing/taker.py`) names nobody for a parked record, and `merging.merge_wait`
(`src/lem/model/owner/merging.py`) gives the owner's wait for a record with an intent, so
`due.server_merges` is False. Task suite-merge broke each check alone on 2026-12-10: the rows
"his park" and "a merge call on record" of `tests/unit/board/duties/test_merge_duty.py` stayed
green. The `ReleaseHold` part of `held` and the `accepted` part of `waits` do decide. The code
does what it should; a reader of the duty meets two checks that cannot change its answer.

Decided against: only a reader of the code meets it, and its removal is a refactor.
