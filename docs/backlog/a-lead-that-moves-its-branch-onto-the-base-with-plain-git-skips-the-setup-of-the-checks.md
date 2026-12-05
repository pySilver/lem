---
worth: yes
where: src/lem/model/landing/setup_due.py
added: 2026-12-05
---
# A lead that moves its branch onto the base with plain git skips the setup of the checks

In the task `answered-reply-clears` (pull request 208, merged 2026-12-05), the lead fast-forwarded
its branch onto `origin/main` with plain git during the build. `Landing.setup_due` is set only by
the landing's own move of the base (`app/landing/base_setup.py`), so no setup was due when the
landing began: its first run of the checks used the worktree's old `.venv` and failed, and a repair
builder ran `uv sync --locked` by hand before the second run passed. Nothing wrong landed; the cost
was one red run (about 25 minutes of checks here) and one builder.

What a reader could get wrong: this is no defect of `setup_due` for the landing's own move. The gap
is a move of the base that the landing did not make.

The fix: the landing's check of the setup compares the commit of the base that the worktree's
branch now holds with the one the last setup ran on, so any move of the base, by the landing, a
lead or a person, makes the setup due; or the lead's and builder's briefs forbid a move of the base
outside `lem land`. The first holds whoever moves the branch.

Surfaced in the merge review of `answered-reply-clears` ("Worth a look"), which said no item held
it.
