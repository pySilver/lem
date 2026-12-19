---
worth: later
where: src/lem/app/landing/owner_repair_end.py:at_stop
added: 2026-12-19
---
# an earlier Repair at the merge call keeps the end of a later Repair at the review's stop from being recorded

the owner answers Repair at the merge call, its builder commits, the next round is the third in a row with a must-fix and stops, he answers Repair at the stop, and its fix builder commits nothing; at_stop sees the merge repair still running (no end, landing.proposed kept by begin.again), sends --none to the merge path, whose ending check refuses beside the wait of review_fix.holds, so the session cannot end that Repair and the stop's question never goes back to him; the task waits with a refusal, and no data is lost

Seen in the change by review round 2 of task repairs-carry-their-fix (2026-12-19), as a should over the bar.
