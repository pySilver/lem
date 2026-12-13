---
worth: later
where: src/lem/app/asks/inbox_thread.py:reply_notes
added: 2026-12-13
---
# A note on his pick in a late Inbox answer is lost

He picks B on a closed question with the note 'and drop the empty rows too' in the pick's note field (body 'Answered 1 question.'); answering.applied records nothing for the closed question and keeps the reply as read, and reply_notes reads only the body, so the note reaches neither notes nor recorded, and no retry gives it.

Seen outside the change by review round 1 of task a-late-inbox-answer-delivers-its-note-once (2026-12-13); the base commit has it.
