# Claude Code: what the owner does himself

A part of `../claude-code.md`, read when a step waits for him that no agent may take.

## What the owner does himself

Some steps are not an agent's, with or without the owner's yes in the conversation.

- **A folder's trust.** Claude Code asks whether the owner trusts a folder the first time a
  session starts in it, and Codex asks the same. That holds for a repository an agent made
  minutes before. The answer is kept in the owner's configuration, so it is his: say which
  session waits and where, and go on with other work. Do not answer the prompt, and do not go
  around it. A task's session that opens in a folder never trusted shows the dialog with "No,
  exit" selected first (the trial of 2026-11-21), and waits there for him. A task's session opens in
  the main checkout, which he trusts, and works in the task's worktree by its path: a session started
  in the worktree itself has no plugin installed for the project and none of the folder's own
  Claude Code settings (lem-scratch, Claude Code 2.1.330, 2026-11-21).
- **A review of Codex's hooks.** Codex asks "Hooks need review: N hooks are new or changed" when
  a hook it runs is new or changed since his last answer, Lem's own hooks after an update of Lem
  too (`hooks/codex.json`; three plan talks of Lem, 2026-12-21). The answer is kept in his Codex
  configuration, so it is his. In the reviewer's pane of a plan talk, `lem seat prompt`
  (`second-opinion.md`) holds the task with one row in "Waits for you" that names the pane, and
  the talk goes on by itself after his answer. Do not answer the prompt, do not go around it, and
  change no trust and no setting of Codex.
- **A read outside the working directories.** Claude Code asks for permission to read outside
  the working directories the first time a session reads a file of Lem's plugin or of its app
  (seen 2026-11-24). The answer goes into his settings, so it is his: say which session waits,
  and give him the allow rule that the row of `lem doctor` for this question names.
