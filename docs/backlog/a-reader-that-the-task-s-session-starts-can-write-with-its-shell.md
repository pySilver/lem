---
worth: later
where: skills/lem/harness/claude-code/ask-experts.md
added: 2026-12-14
---
# A reader that the task's session starts can write with its shell

In a task's session of Claude Code, the grilling of the criteria starts each `claude` seat as the
`Agent` tool's `Plan` agent (`skills/lem/harness/claude-code/ask-experts.md`, "The grilling"), in
the main checkout, where the task folder of `merge-agent-reads-the-task-folder` holds
`criteria.md`. The `Plan` agent has no Edit or Write tool, but it has Bash with no sandbox, and the
reach rule of the session's hook checks git commands and the commands in the owner's name, never a
file that a shell command writes (`skills/lem/harness/claude-code/task-session.md`, "The reach
rule": "A file that a shell command writes (`sed -i`, `cat >`) is not checked"). So a grilling
agent's `echo x > MAIN/.lem/state/tasks/merge-agent-reads-the-task-folder/criteria.md` would change
the criteria that wait for the owner's yes, and only its brief's "change no file" stands in the way;
`ask-experts.md` says as much for the experts. Read in the texts on 2026-12-14, not run.

The same holds for each other reader that the session starts as its own agent: an expert on the
`Plan` agent; an expert, a grilling agent and a `codex` persona started with `spawn_agent` in a
Codex session, which write where the session writes (`skills/lem/harness/codex.md`, ask-experts);
the scout on Lem's default seat, a `lem-builder` subagent (`skills/lem/stages/interview.md`, step
1); and the landing's read review, which writes its own review files and which the reach rule lets
write the task's worktree (`skills/lem/harness/claude-code/ask-merger.md`). A reader of
`lem seat run` is held by a tool list or a sandbox instead (`src/lem/adapters/seat_command.py`).
