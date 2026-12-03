---
worth: no
where: src/lem/board/duties/runner.py:cleared
added: 2026-12-03
---
# A list of workspaces that cannot lose a gone folder writes its line to serve.log at each tick

The board server's duties run a tick about every 20 seconds. At the start of each tick, `cleared`
in `src/lem/board/duties/runner.py` takes the gone folders off the list of workspaces. When that
write fails (the list `workspaces.json` in Lem's home folder is not writable, say), `cleared`
writes the line "the list of workspaces kept its gone folders: Refusal: ..." to `serve.log` at
each tick while the failure holds, about 4,320 lines a day (86,400 s / 20 s), with no memory of
the line it wrote at the tick before. A duty's problem on the board writes its line once while it
holds (`noted` in `src/lem/board/duties/seams.py`).

Seen outside the change by the builder of task serve-log-notes-problem-once (2026-12-03); the base
commit has it.
Decided against: no run of today has a list of workspaces that Lem cannot write.
