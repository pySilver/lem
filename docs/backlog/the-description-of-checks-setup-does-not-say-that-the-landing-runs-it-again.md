---
worth: no
where: src/lem/settings/team.py:Checks
added: 2026-11-30
---
# The description of checks.setup does not say that the landing runs it again

The description of `Checks.setup` is "checks.setup: what a new worktree needs first, a list".
Since the task rebase-with-new-lock-runs-setup, `lem land base` also runs `checks.setup` in the
task's worktree after a move onto a base that changed a dependency file, such as `uv.lock`, and
the description does not say so. Both builders of that task saw it.

Decided against: the description is the form of the value that a refusal of a bad settings file names, as each other key's is, and it is not false; `docs/settings.md` and the comment of `lem init`'s template say when the setup runs.
