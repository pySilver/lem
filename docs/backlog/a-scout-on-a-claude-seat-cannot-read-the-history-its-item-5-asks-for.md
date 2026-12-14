---
worth: later
where: skills/lem/prompts/scout.md
added: 2026-12-14
---
# A scout on a Claude seat cannot read the history its item 5 asks for

Item 5 of `skills/lem/prompts/scout.md` asks the scout for what was tried before in the files it
names, "from `git log` there". A project whose settings name the builder's seat on a Claude agent
starts the scout with `lem seat run SLUG scout`, which runs it as a reader with the tools
`Read,Glob,Grep` and no shell (`claude_reader` in `src/lem/adapters/seat_command.py`, where
`access.shell` is `None`). That scout cannot run `git log`, so its report has no history of the
nearest code, and the interview's guesses go on without the reverts and the changes taken back
that item 5 exists to show. On Lem's default seat the scout is a `lem-builder` subagent with a
shell, and on a Codex seat its read-only sandbox runs `git log`, so only the Claude seat of the
settings misses it.

Task `merge-agent-reads-the-task-folder` repaired item 6 of the same file for that seat (the topics
read from `.lem/settings.toml` with no shell), and left item 5 as it was. A repair gives the scout
seat the merge agent's read-only shell (`Access.shell` and `Access.git`), or names the commits in
its brief. Read in the code on 2026-12-14, not run.
