---
worth: later
where: src/lem/cli/uninstall/repos.py:read
added: 2026-12-13
---
# The worktree scan follows symbolic links before the open-task check

A link .lem/worktrees/alias to the worktree of the open task shop passes one.is_dir(), its name is no open slug, and removed_trees passes it to git worktree remove, so lem uninstall --force with all can remove the open task's worktree.

Seen outside the change by review round 1 of task uninstall-keeps-worktrees-outside-lem (2026-12-13); the base commit has it.
