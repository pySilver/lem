---
worth: no
where: src/lem/app/sessions/queued.py:syncs
added: 2026-12-12
---
# An update's hand-over of a feature's sync session loses the queue's exception for a sync

After an update, the hand-over of a queued feature's sync session asks for a session with why=update, and syncs grants the queue's exception only to sync, so the fresh session gets queued-after, whose fix is the owner's word.

Seen outside the change by review round 1 of task standing-texts-in-the-system-prompt (2026-12-12); the base commit has it.

Decided against: the board's sync duty opens a new sync session at the next base commit
