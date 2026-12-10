---
worth: no
where: src/lem/app/sessions/closing_job.py:closed
added: 2026-12-10
---
# A job's close says closed when the owner selected its session at the last moment

`lem session close-job --session S-7`, the last step of a night: `closed` reads agterm's list,
finds S-7 not selected, and calls the terminal's close with `when_unselected=True`. When the owner
selects S-7 between that read and the close, agterm's adapter closes nothing, yet `closed` returns
`"closed": true`, with no read after the close. S-7 stays open, and nothing closes it later.

Seen by the plan talk of task suite-questions-and-sessions (2026-12-10); the base commit has it.

Decided against: the window is the time between two agtermctl calls, and the session he selected stays open for him, as Lem wants
