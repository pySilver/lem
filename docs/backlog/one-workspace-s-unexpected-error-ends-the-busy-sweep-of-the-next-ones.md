---
worth: later
where: src/lem/addons/inbox/busy_retry.py:problem_of
added: 2026-12-11
---
# One workspace's unexpected error ends the busy sweep of the next ones

With the owner busy and the Inbox running, a RuntimeError from busy_repos.owed in the first workspace escapes problem_of (it catches only Fault, Refusal and OSError), so passed stops and later workspaces get no busy sweep at each interval while it lasts, and a look's own unexpected error is then never raised by cycle.

Seen outside the change by review round 1 of task suite-board-and-server (2026-12-11); the base commit has it.
