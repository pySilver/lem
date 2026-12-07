---
worth: no
where: src/lem/board/views/panel/phase_lines.py:line_of
added: 2026-12-07
---
# The note The cause under a finished investigation reads as a label

A finished Investigation step of a task's Progress card shows the investigation's call as its
note: `line_of` in `src/lem/board/views/panel/phase_lines.py` returns `telling.CALLS[call]`. For
the bug `export-misses-the-last-day` of `tests/fixtures/board/eight_steps.py`, whose investigation
found its cause, the note is "The cause". The developer persona of the task
progress-steps-fit-a-phone (its second personas' read, 2026-12-07) read "The cause" as the step's
label, not as what the investigation found.

Decided against: the note is true as written, and it reads short, not wrong.
