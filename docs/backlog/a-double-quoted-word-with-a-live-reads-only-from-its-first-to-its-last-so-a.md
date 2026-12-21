---
worth: later
where: src/lem/hooks/shell_parts.py:code_of
added: 2026-12-21
---
# a double-quoted word with a live $( reads only from its first $( to its last ), so a backtick span after that text goes unread

a builder in the main checkout who writes echo "`echo $(date)` done (ok) `git push`": reach_bash.commands gives date, done and ok and no git push, at the base and at the tip, while Bash runs the last span; the known limitation of the plan (echo "names \`x\` and `git push`") is a sibling; it takes a word that holds a live $( and a later backtick span around a git change

Seen outside the change by review round 8 of task read-escaped-code-marks (2026-12-21); the base commit has it.
