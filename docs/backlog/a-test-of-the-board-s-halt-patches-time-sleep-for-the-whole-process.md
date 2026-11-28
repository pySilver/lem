---
worth: no
where: tests/unit/board/service/test_review.py:test_stop_waits_for_the_claim_after_the_listener_closes
added: 2026-11-28
---
# A test of the board's halt patches time.sleep for the whole process

`test_stop_waits_for_the_claim_after_the_listener_closes` does `monkeypatch.setattr(halt.time,
"sleep", finished)`, which replaces `time.sleep` for the whole process, not only the sleep of
`lem.board.halt.gone`. Today nothing else sleeps while the patch holds: `gone` calls `halt.free`,
which the test patches, and `claim.released`, which starts no process. A later change that makes
the loop start a subprocess with a timeout would let `Popen._wait` call the patched sleep, and the
test would count a wait that `gone` did not make, as `tests/hooks/test_stop.py` did under load
(1 of 40 runs failed with StopIteration on base 260922de while all ten cores were busy).

Seen outside the change by the builder of task stop-hook-test-patches-own-sleep (2026-11-28); the base commit has it.

Decided against: no run fails today, and only a reader of the code meets it
