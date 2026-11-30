---
worth: later
where: src/lem/app/landing/base_polish.py:polish
added: 2026-11-30
---
# After the reset that rebase-again asks for, a pass that is not done keeps a start the branch no longer holds

A base rebase drops a duplicate patch, polish starts at the rebased tip A, the builder commits nothing, main moves; base refuses rebase-again and asks for git reset --hard BEFORE; the next base rebases from BEFORE, A is no ancestor of it, carried keeps A, and --done refuses rewritten; a second lem land polish and a start over both keep A

Seen outside the change by review round 1 of task polish-pass-survives-a-moved-base (2026-11-30); the base commit has it.
