---
worth: later
where: src/lem/hooks/shell_parts.py:closed
added: 2026-12-21
---
# a backtick span between two $(...) inside apostrophes is read as single-quoted text

a builder who writes echo "$(true) ' `git push` ' $(true)" in the main checkout: Bash runs the span (an inert form printed RAN3), and the hook, at the base and at the tip, reads the text from the first $( to the last ), where the apostrophes make the span single-quoted, so the push passes; it needs apostrophes and two substitutions around a backticked command in one word

Seen outside the change by review round 1 of task read-escaped-code-marks (2026-12-21); the base commit has it.
