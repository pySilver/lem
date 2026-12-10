---
worth: no
where: src/lem/app/sessions/closing.py:once
added: 2026-12-10
---
# A task's close records a close of a session the owner selected at the last moment

`lem session close export-notes --why handoff --when-unselected`: `once` reads agterm's list,
finds the session not selected, puts a `Close` on the task's record, then calls the terminal's
close. When the owner selects the session between that read and the close, the close does
nothing, and the loop waits for him to leave. When a wake of the session comes in that wait, the
command ends with `closed: false, woken: true`, and the `Close` stays on the record of a session
that stays open and has work again.

Seen by the plan talk of task suite-questions-and-sessions (2026-12-10); the base commit has it.

Decided against: it needs the owner's select between two agtermctl calls and a wake in the wait after it, and nobody met it
