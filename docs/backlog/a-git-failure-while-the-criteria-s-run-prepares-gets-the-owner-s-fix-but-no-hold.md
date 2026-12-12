---
worth: no
where: src/lem/app/landing/checks_criteria.py:prepared
added: 2026-12-12
---
# A git failure while the criteria's run prepares gets the owner's fix but no hold

a failed git merge-base TIP origin/main (or rev-parse, remote, status, diff) in prepared raises checks_git.refused, code git, with the fix 'the owner reads git's words, puts the worktree right, and runs the step again', before the try of checks_criteria.red: no hold goes on, and the guard keeps its status wakes

Seen outside the change by review round 2 of task owner-refusals-hold-the-task (2026-12-12); the base commit has it.

Decided against: it needs a repository broken before the run starts, such as a missing origin/main after the landing's fetch, and the refusal already names the owner
