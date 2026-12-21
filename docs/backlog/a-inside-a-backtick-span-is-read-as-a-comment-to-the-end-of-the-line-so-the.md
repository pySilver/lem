---
worth: later
where: src/lem/hooks/shell_parts.py:TOKEN
added: 2026-12-21
---
# a # inside a backtick span is read as a comment to the end of the line, so the commands after the span go unread

a builder who writes echo `echo #` ; git push, or echo "$(echo `echo #` ; git push)", in the main checkout: the hook reads only echo, at the base and at the tip, while Bash ends the span at its backtick and runs the push; it takes a # after a space inside a backtick span

Seen outside the change by review round 4 of task read-escaped-code-marks (2026-12-21); the base commit has it.
