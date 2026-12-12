---
worth: later
where: src/lem/cli/doctor/active.py:codex_session_parts
added: 2026-12-13
---
# lem doctor checks no Claude Code mailbox hook for a Claude reviewer of a Codex session

A project sets `seats.session` to Codex and leaves the reviewer at Lem's default, Claude Code. The
Claude reviewer of the plan talk gets pane mail (`seat_needs.GETS_MAIL`), and its wake needs the
mailbox recipe's hook in `~/.claude/settings.json`, on the `StopFailure` event too. With the
session on Codex, `codex_session_parts` gives the mailbox part as `tool_row` of `mailbox-chat.py`
on the `PATH` alone, in place of `mailbox.mailbox_row`, which reads the hook's events, so
`lem doctor` passes on a Mac where that reviewer's wake is not set up. The writer of the task
codex-seats-must-fix-left-open found it by reading the code (2026-12-12); no run checked it.
