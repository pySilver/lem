---
worth: no
where: src/lem/app/landing/clean_server.py:unclean_of
added: 2026-12-12
---
# The fix of a probe's row in Waits for you names the task's worktree, not the probe

The board server's cleanup of the task export-notes meets its probe `export-notes.probe-1`, in
which `pid 4242 (node)` runs, so the removal of `lem probe remove` refuses with the code `probe`,
which is in `KEPT`. `unclean_of` writes the row of "Waits for you": its why names
`export-notes.probe-1` and the process, and its fix reads "stop each process the way it was
started, then run lem probe remove export-notes --probe export-notes.probe-1 again. The worktree
is /repo/.lem/worktrees/export-notes. Lem tries the cleanup again by itself in a few minutes". The
path after "The worktree is" is the task's own worktree, not the probe's
`/repo/.lem/worktrees/export-notes.probe-1`.

Decided against: the row's why and fix name the probe by its name, and the path shows only when a process still holds a probe at the server's cleanup
