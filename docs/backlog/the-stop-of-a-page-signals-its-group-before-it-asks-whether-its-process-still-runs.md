---
worth: no
where: src/lem/adapters/plannotator_stop.py:stop
added: 2026-12-04
---
# The stop of a page signals its group before it asks whether its process still runs

`stop(pid, held)` sends `os.killpg(pid, SIGTERM)`, waits up to 5 seconds, then sends
`os.killpg(pid, SIGKILL)`, and only `gone` asks `held.poll()`. When the page's program that this
command started has already exited and been reaped by an earlier `poll()`, its pid, which is its
group's id, may belong to another process group by then, and the term goes to that group. No
caller reaches it today: `lem ask page` stops only a page whose program still runs (seen by the
builder of task 5 of questions-on-plannotator).
Decided against: no caller of today stops a page whose program was reaped
