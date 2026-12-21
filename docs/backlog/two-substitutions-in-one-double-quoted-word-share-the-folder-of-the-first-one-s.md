---
worth: later
where: src/lem/hooks/shell_parts.py:code_of
added: 2026-12-21
---
# two substitutions in one double-quoted word share the folder of the first one's cd

A builder in /main writes echo "$(cd /wt && pwd) $(git commit -m x)"; code_of joins the two substitutions into one line, so the reader runs the second in /wt while Bash runs it in /main, and the commit passes; only a line with a cd in one substitution and a git change in a sibling substitution of the same quoted word reaches it.

Seen outside the change by review round 2 of task keep-the-subshell-folder-local (2026-12-21); the base commit has it.
