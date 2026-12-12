---
worth: no
where: src/lem/adapters/harness_claude.py:ClaudeHarness.transcripts
added: 2026-12-11
---
# The transcripts of a task shaped here hold the owner's whole session

The owner talks about releases for an hour in a session, then types `/lem new auto release on
merge` and answers `here`. The open writes a line of the task's `sessions.jsonl` for his Claude
Code session. `ClaudeHarness.transcripts` in `src/lem/adapters/harness_claude.py` then gives his
whole transcript as one of the task's, his hour before the shape and his work after it included,
and `ClaudeHarness.tokens` would count all of it as the task's tokens. No code of the app calls
`tokens` today, and the signs read only the transcripts of the session that carries the task.

Decided against: no reader meets it today; a reader of a task's tokens would have to take the
window of `addons/scan/windows.py`.
