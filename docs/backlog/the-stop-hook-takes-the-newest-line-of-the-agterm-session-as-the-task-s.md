---
worth: later
where: src/lem/hooks/stop_line.py:conversation_in
added: 2026-12-21
---
# the Stop hook takes the newest line of the agterm session as the task's conversation

a lead whose agterm session got a reviewer's line after its own ends its turn while a line waits for the owner in the terminal, and the hook finds that it owns no waiting line, so the row lacks its waiting mark; the line still shows in the terminal; the base has it and the diff does not touch the file

Seen outside the change by review round 1 of task reach-the-task-session (2026-12-21); the base commit has it.
