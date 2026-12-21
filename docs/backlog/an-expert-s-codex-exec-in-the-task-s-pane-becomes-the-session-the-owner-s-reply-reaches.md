---
worth: later
where: src/lem/hooks/session.py:child_of
added: 2026-12-21
---
# An expert's codex exec in the task's pane becomes the session the owner's reply reaches

`child_of` marks an agent as a child of the task's session only when `LEM_REVIEW` or
`LEM_SEAT_WORKER` is set, and `followed` takes any `startup` line with `child: false` in the
open's pane as the task's own session. An agent that the lead starts itself in the task's pane
carries neither mark. In Claude Code an expert of Codex on the ladder of opinions starts as
`codex exec ... -C WORKTREE ...` from the task session's own shell
(`skills/lem/harness/claude-code/ask-experts.md`), so it runs in the task's agterm pane with
`LEM_TASK` and `AGTERM_SESSION_ID` inherited and no child mark. A persona or panel agent the lead
starts, a Codex lead's `claude --print --restricted ...` expert, and a `claude -p` probe a builder
runs do the same.

The task reach-the-task-session used the ladder's experts (decision 6, Fable and Astra), and a
`codex exec` started from its session DDAC0695 wrote a Codex line in its pane during review rounds
4 and 5. `lem session list reach-the-task-session` at 2026-12-21T07:59Z named `harness: codex`,
`agent_session: 01a29791-93b4-7021-be3a-4f7c5b2bfd9d`, and at 09:31Z
`agent_session: 01a297e6-3a3d-78d3-8721-35ffd50a6865`, in place of the task's Claude Code session.
The expert had exited by then. After such a line, the lead's own later `compact` lines carry
another id and are no restart, so the recipient stays on the exited process until the next clear,
resume or open, and the owner's next Inbox reply goes to an agent that is gone. His reply still
waits in the thread for the session's next `lem ask show`.

Seen by review rounds 4 and 5 of task reach-the-task-session (2026-12-21, should 8), and filed
over the bar by the task's session: the experts of the ladder are a normal path.
