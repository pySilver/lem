---
worth: later
where: src/lem/hooks/shell_parts.py:TOKEN
added: 2026-12-21
---
# a # or a << inside ${...} is read as a comment or a here-document

a builder who writes echo ${x:-a;#} ; git push, or the same inside a quoted $(...): the hook reads only echo ${x:-a, at the base and at the tip, while Bash and zsh run the push; it takes a comment mark or a << inside a parameter's default

Seen outside the change by review round 4 of task read-escaped-code-marks (2026-12-21); the base commit has it.
