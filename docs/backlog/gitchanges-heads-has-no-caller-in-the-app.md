---
worth: no
where: src/lem/ports/git_changes.py:GitChanges.heads
added: 2026-12-12
---
# GitChanges.heads has no caller in the app

`GitChanges.heads`, the tip of every local branch in one `git for-each-ref refs/heads`, has no
caller in `src` since the board's watch reads `GitRefs.branch_tips` (task lighter-board-server,
2026-12-12, its decision 37). Only the contract case
`test_every_local_branch_and_its_tip_come_in_one_read` calls it, so a reader of the port finds a
method that nothing in the app uses.

Decided against: only a reader of the code meets it.
