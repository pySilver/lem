---
worth: no
where: skills/lem/harness/claude-code/ask-experts.md
added: 2026-12-12
---
# An agent on a codex seat is not held to the owner's word by the reach hook

An agent on a `codex` seat (an expert of `skills/lem/harness/claude-code/ask-experts.md`, the
grilling agent, the merge agent of `skills/lem/harness/claude-code/ask-merger.md`) runs as
`codex exec -s read-only ...`, a child of the task session's Bash tool. Claude Code's
`PreToolUse` hook does not see the commands that Codex runs, so the reach rule of
`src/lem/hooks/reach.py` never reads them. The child likely inherits `LEM_TASK` and
`CLAUDE_CODE_SESSION_ID`. If the read-only sandbox let `lem land merge SLUG --by owner --typed
"Yes."` run, the app would find the owner's typed words in the session's transcript and merge.
Nobody tested whether the sandbox stops the call.

Seen by the writer of task every-agent-held-to-owner-word (2026-12-12).

Decided against: no run shows it happens; a merge writes Lem's state and calls GitHub, which Codex's read-only sandbox is meant to stop, and each brief of a codex seat now says to run no command in the owner's name
