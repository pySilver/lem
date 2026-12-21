---
worth: later
where: src/lem/hooks/session.py:child_of
added: 2026-12-21
---
# An agent started in the task's pane with no child mark becomes the session the owner's reply reaches

`child_of` marks an agent as a child of the task's session only when `LEM_REVIEW` or
`LEM_SEAT_WORKER` is set, and `followed` takes any `startup` line with `child: false` in the
open's pane as the task's own session. A process that an agent of the task starts in its pane,
with `LEM_TASK` and `AGTERM_SESSION_ID` inherited, writes such a line. The record shows one kind:
a `claude -p` probe that a builder runs, seven such lines in the task
`lem-subagents-keep-cache-an-hour`; three more tasks hold a `startup` from another folder in the
lead's own pane (`codex-seats-must-fix-left-open`, `a-tester-writes-the-tests`,
`board-update-button-does-nothing`) (review 6 of reach-the-task-session, should 16, 2026-12-21,
from their `sessions.jsonl`). A Codex lead's `claude --print --restricted ...`
expert of `skills/lem/harness/codex.md`, which does not unset `AGTERM_SESSION_ID` as
`start-nap.md` does, and an expert's `codex exec` from a Claude Code session's shell may do the
same; no record shows either, and neither was tried.

After such a line, the lead's own later `compact` lines carry another id and are no restart, so
the recipient stays on the exited process until the next clear, resume or open, and the owner's
next Inbox reply goes to an agent that is gone. His reply still waits in the thread for the
session's next `lem ask show`.

Seen by review rounds 4 and 5 of task reach-the-task-session (2026-12-21, should 8), and filed
over the bar by the task's session, because a record shows the input.
