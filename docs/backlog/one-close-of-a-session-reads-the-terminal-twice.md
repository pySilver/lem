---
worth: no
where: src/lem/app/sessions/closing_job.py
added: 2026-12-12
---
# One close of a session reads the terminal twice

One close of a job's session reads agterm's tree twice: `closing_job` calls `seen.panes_of` for
the sessions, then `seen.grounds_of` for the programs in their panes, two `agtermctl tree` calls,
where one `seen.look` gives both from one read of the tree (task lighter-board-server made
`seen.look` one read, 2026-12-12).

Decided against: a cost of one `agtermctl tree` call for each close, which no person waits for.
