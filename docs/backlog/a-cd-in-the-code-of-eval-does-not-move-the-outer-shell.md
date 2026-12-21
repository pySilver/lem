---
worth: later
where: src/lem/hooks/reach_bash.py:inner
added: 2026-12-21
---
# a cd in the code of eval does not move the outer shell

A builder in /wt writes eval 'cd /main' && git commit -m x; the reader reads eval's code as a line of its own with its own folder, so the commit stays in /wt and passes while Bash runs eval in the current shell and the commit in /main; only an eval that changes folder reaches it.

Seen outside the change by review round 1 of task keep-the-subshell-folder-local (2026-12-21); the base commit has it.
