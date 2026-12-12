---
worth: later
where: skills/lem/prompts/session.md
added: 2026-12-12
---
# An old pane finds no row for a task whose record does not read

The owner skips a release: Lem 0.4.28 opened the session of the task `report-dates-stay-whole`,
and `brew upgrade lem` installs 0.4.30, which cannot read that task's record, so a session of the
task repairs it (`skills/lem/stages/record.md`). When agterm starts the old pane again, it takes
"First: is this the task's newest session?" of `skills/lem/prompts/session.md` and runs `lem
session list`, which leaves out a task whose record the release cannot read
(`src/lem/app/task_reads.py::visible`). The old pane finds no row to compare with and goes on as
the newest session: it takes `stages/record.md` beside the repair session, or, with the header of
the standing texts in its system prompt (`skills/lem/harness/claude-code/system-prompt.md`), it
writes `handoff.md` over the repair session's before `lem session next --update` refuses it with
`taken-over` (`src/lem/app/sessions/handing.py`).

Seen by the plan talk of task standing-texts-in-the-system-prompt (question 1, 2026-12-11), and
filed by its polish pass (2026-12-12).
