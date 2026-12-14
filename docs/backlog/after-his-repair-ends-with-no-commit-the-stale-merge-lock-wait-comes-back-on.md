---
worth: later
where: src/lem/board/views/telling.py:merge_wait
added: 2026-12-14
---
# after his repair ends with no commit, the stale merge-lock wait comes back on the card and the panel's head

his merge waits on another task's merge lock (MergeWait behind other-task) and is refused under the lock with nothing kept, he answers Repair, and the builder ends it with no commit (lem land repair --none); owner_repair.running is then None and no intent is on record, so the old MergeWait is again the newest wait mark and the card and the head say 'Waits for the merge of other-task' while the merge question is his; the base shows the same line after that refused merge with no repair

Seen outside the change by review round 3 of task owner-repair-at-the-merge-gets-its-review (2026-12-14); the base commit has it.
