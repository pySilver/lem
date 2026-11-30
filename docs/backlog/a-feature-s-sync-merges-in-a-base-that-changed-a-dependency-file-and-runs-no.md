---
worth: later
where: src/lem/app/tasks/sync_tip.py
added: 2026-11-30
---
# A feature's sync merges in a base that changed a dependency file and runs no setup

a feature's sync merges origin's base, which adds python-multipart to pyproject.toml and uv.lock, into the feature's worktree and runs no checks.setup; the landing's setup_due.start forks from the synced tip, so it misses the file too, and the checks fail on the missing package until uv sync --locked runs by hand

Seen outside the change by review round 2 of task rebase-with-new-lock-runs-setup (2026-11-30); the base commit has it.
