---
worth: later
where: src/lem/model/owner
added: 2026-11-30
---
# A wait row of an interview counts its time from the interview's start

In a picture of his board that the owner sent on 2026-11-29, the row of "Waits for you" for a task
in its interview said 36m, while he had answered the session's newest question minutes before. The
row's time counts from the start of the interview, not from his newest answer, so a session that
he keeps answering looks as if it waited for him the whole time. Another task's session relayed the
report to task board-card-opens-at-once, which did not read the code of the row's time; the rows
of "Waits for you" get their moment in `src/lem/model/owner/` (`need.py`, `held.py`).
