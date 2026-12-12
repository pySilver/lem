---
worth: later
where: src/lem/cli/uninstall/repos.py:removed_trees
added: 2026-12-12
---
# Uninstall runs git worktree prune across the whole repository

After its own removals, lem uninstall with all runs git worktree prune in the repository's root, so a developer's own worktree on an external volume that is not mounted loses its entry and its index, the case src/lem/adapters/git_cli_worktrees.py documents; each git worktree remove before it already drops its own entry.

Seen outside the change by review round 1 of task no-clone-in-a-task-folder (2026-12-12); the base commit has it.
