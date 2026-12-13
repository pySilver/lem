---
worth: later
where: src/lem/app/asks/took_inbox.py:took
added: 2026-12-13
---
# Two concurrent takes of one task both give the same note

Two lem ask took runs read the same unhandled reply before either writes; the second write finds nothing new, but both return read.notes from their own read, so the note comes twice.

Seen outside the change by review round 1 of task a-late-inbox-answer-delivers-its-note-once (2026-12-13); the base commit has it.
