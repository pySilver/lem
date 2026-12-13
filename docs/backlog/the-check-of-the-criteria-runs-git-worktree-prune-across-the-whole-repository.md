---
worth: later
where: src/lem/app/landing/checks_red_places.py:removed
added: 2026-12-13
---
# The check of the criteria runs git worktree prune across the whole repository

After it removes the two worktrees of a check of the criteria (`SLUG.red-tip` and `SLUG.red-base`), `removed` runs `git worktree prune` in the task's checkout. The prune acts on every worktree of the repository, so a developer's own unlocked worktree on an external volume that is not mounted, such as `/Volumes/Ext/shop-feature`, loses its entry and its index each time a landing runs the check of the criteria; each `git worktree remove --force --force` before it already drops its own entry. `src/lem/adapters/git_cli_worktrees.py` documents the case and never prunes for it, and `lem uninstall` dropped the same prune in task uninstall-keeps-worktrees-outside-lem.

Seen outside the change by the plan talk's defender and the builder of task uninstall-keeps-worktrees-outside-lem (2026-12-13); the base commit 8345c5153 has it.
