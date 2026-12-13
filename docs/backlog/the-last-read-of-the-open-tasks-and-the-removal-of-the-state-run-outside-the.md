---
worth: later
where: src/lem/cli/uninstall/repos.py:emptied
added: 2026-12-13
---
# The last read of the open tasks and the removal of the state run outside the workspace lock

unchanged() reads the tasks, then computer.removed(repo.state) deletes .lem/state/; a lem task open that publishes its record under the workspace lock between the two loses that record.

Seen outside the change by review round 1 of task uninstall-keeps-worktrees-outside-lem (2026-12-13); the base commit has it.
