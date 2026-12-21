---
worth: later
where: src/lem/hooks/reach_bash.py:Folders
added: 2026-12-21
---
# a cd option or cd - is read as the folder's name

A builder whose shell is in its worktree /wt writes cd -- /main && git commit -m x, or cd /main && cd /wt && cd - && git commit -m x; the reader takes the word after cd as the folder and gives /wt/-- or /wt/-, under the worktree, so the change passes while Bash runs the commit in /main; only these two forms of cd reach it, and a git command with -C is not affected.

Seen outside the change by review round 1 of task keep-the-subshell-folder-local (2026-12-21); the base commit has it.
