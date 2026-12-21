---
worth: later
where: src/lem/addons/inbox/replies.py:reply
added: 2026-12-21
---
# the Inbox can wake a session that took over during its read of the thread, and then send the same reply again

The owner replies in the Inbox while session A of a task carries it; the board's look reads the thread for A, and session B takes over in those seconds; waking.sent wakes B but the entry records A in woke_sessions, so the next look can wake B again with the same reply; the second wake only repeats a line that the session reads from files.

Seen outside the change by review round 1 of task reach-the-session-in-another-window (2026-12-21); the base commit has it.
