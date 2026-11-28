---
worth: no
where: src/lem/adapters/notify_push_send.py:recorded
added: 2026-11-28
---
# The push record in Lem's home passes no test fence of its own

While the test entry sets `LEM_TEST_ROOT`, `notify_push_send.recorded` appends a push line to
`RECORD` in Lem's home with a plain `open("ab")`, and passes neither `fence.inside_test_root` nor
the home's marker (`home_marked`, `home_for_writing`). `notify_push_devices.changing` holds
`locks.held(home / "push.lock")` just before it, and that lock passes the fence, so a home outside
the run's root trips there first. A caller that reached `recorded` without that lock would write
into a home outside the root with no trip.

Decided against: the fenced lock before it covers every caller today.
