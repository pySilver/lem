---
worth: later
where: src/lem/board/duties/queue.py:tick
added: 2026-12-12
---
# A queued task starts only when no run waits, so held places keep it waiting for hours

The board's queue duty gives a queued task its turn only while no run of any repository waits in
the machine's load line (`tick`, which reads `checks_queue.waits`). It does not look at whether a
place is free. On the owner's Mac on 2026-12-12, the places were held for 114 and 105 minutes of
about 125 (the card of obstacle 2 of the task fewer-test-runs-at-once). While a place is held, the
next landing or test run waits in the line, so a task queued behind one that already landed gets
no turn for most of that time. Since that task, the Mac counts 1 landing and 1 test run at a time
by default, so more runs wait in the line than with 2, and a queued task can wait for hours. The
owner chose to keep the queue's rule in that task and to file this item (his O2a).
