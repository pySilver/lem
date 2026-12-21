---
worth: later
where: src/lem/hooks/reach_bash.py:Folders
added: 2026-12-21
---
# a cd that the shell skips after a failed test still moves the folder

A builder whose shell starts in the main checkout /main writes test -d sub && cd sub; git commit -m x where sub does not exist; Bash skips the cd and runs the commit in /main, but the reader gives /main/sub, a folder that does not exist, and the hook does not refuse the commit as one in the main checkout; only a cd behind a condition that fails reaches it, and a git command with -C is not affected.

Seen outside the change by review round 2 of task keep-the-subshell-folder-local (2026-12-21); the base commit has it.
