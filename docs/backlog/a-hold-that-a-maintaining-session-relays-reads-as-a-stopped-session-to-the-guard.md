---
worth: no
where: src/lem/app/sessions/guard_due.py:due
added: 2026-12-01
---

# A hold that a maintaining session relays reads as a stopped session to the guard

The task test-line-holds-only-tests waited on the owner's hold on test runs, which a maintaining
session relayed to it on 2026-11-30 (decision 7 of the task, only a decision). The task's record
has no form for such a hold, so the board server's guard read the wait as a stopped session and
sent `lem: test-line-holds-only-tests status` into the task's session four times, at about 23:31,
00:17, 01:03 and 01:48 UTC, once every 45 minutes, each a turn of the session with nothing to do.

Decided against: only a hold relayed by a maintaining session meets it, and it costs a few short turns
