---
worth: later
where: src/lem/app/tasks/again_file.py:asked
added: 2026-12-21
---
# two asks of one start again written at the same moment can lose the newer question's receipt

the owner meets it when two sessions run lem task again SLUG --ask for one task at the same moment: asked reads again.json, adds its ask and writes the file whole with no lock, after the send, so when the session of the older question writes last the newer receipt is gone, both commands say they sent it, and his later pick on the older question is not refused as older; the base has the same asked; what limits the harm is that the pick that proves is still his own pick of Start again on a question Lem sent him, and a pick on the newer question is refused and starts nothing

Seen outside the change by review round 9 of task reach-the-task-session (2026-12-21); the base commit has it.
