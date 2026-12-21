---
worth: later
where: src/lem/hooks/shell_parts.py:TOKEN
added: 2026-12-21
---
# a << shift inside $((...)) is read as the start of a here-document, so the lines after it go unread

a builder who writes x=$((1<<2)), a new line, then git push origin main: reach_bash.commands gives only 1<<2, at the base and at the tip, inside a quoted $(...) too, while Bash runs the push; it takes a shift and a git change on a later line of one command

Seen outside the change by review round 4 of task read-escaped-code-marks (2026-12-21); the base commit has it.
