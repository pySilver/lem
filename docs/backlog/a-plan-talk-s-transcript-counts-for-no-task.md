---
worth: later
where: src/lem/adapters/claude_transcript.py:task_named
added: 2026-12-07
---
# A plan talk's transcript counts for no task

`claude_transcript.task_named` reads a transcript's task only from the launch line of a task's own
session, `Read .../.lem/state/tasks/SLUG/session.md and follow it.` (`LAUNCH`). The plan talk's
defender starts with `Read .../.lem/state/tasks/SLUG/talk-brief.md and follow it.`, which `LAUNCH`
does not match, and the plan talk's session puts no line in the task's `sessions.jsonl`. So for
the task `night-and-retro-from-his-questions`, `ClaudeHarness.transcripts` gives the two task
sessions of its `sessions.jsonl` and not the defender's transcript, and `lem corrections said`
gives a message the owner typed in the defender's pane with `task: null`.

