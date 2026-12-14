---
worth: later
where: src/lem/board/views/checks/glance.py:actor_of
added: 2026-12-14
---
# the Checks tab says 'You merge it' during the round of his repair

after his repair's builder commits, lem land start moves the task to landing and keeps the proposal of tip A, so the repair stays running; merging.repairing needs an open task and gives None, and actor_of reads merging.owner_reason, whose merge.authority gives owner_repair.HELD first with no status check, so the merge step says 'You merge it' in his look through the checks and the review round of the repair

Seen in the change by review round 3 of task owner-repair-at-the-merge-gets-its-review (2026-12-14), as a should over the bar.
