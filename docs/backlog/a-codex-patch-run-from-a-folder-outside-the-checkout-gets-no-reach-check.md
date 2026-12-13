---
worth: later
where: src/lem/hooks/reach_place.py:task_of
added: 2026-12-13
---
# A Codex patch run from a folder outside the checkout gets no reach check

a Codex lead runs cd /tmp && apply_patch with a patch that adds a file of the main checkout: Codex gives the patch's folder as the hook's cwd, a Codex session has no CLAUDE_PROJECT_DIR, so task_of finds no checkout in /tmp and the patch goes through; Codex's workspace_cwd, which names the session's folder, is not read

Seen outside the change by review round 2 of task codex-seats-must-fix-left-open (2026-12-13); the base commit has it.
