---
worth: later
where: src/lem/hooks/shell_parts.py:tokens
added: 2026-12-21
---
# the hook never reads the body of a here-document whose end word is unquoted, where Bash runs a substitution

a builder in the main checkout who writes cat <<EOF, a new line, $(git push), a new line, EOF: reach_bash.commands gives only cat <<EOF at the base and at the tip, while Bash and zsh run the push; the base refused such a line only when it also held an escaped backtick (No escaped character), which criterion 1 removes; it takes a git change inside a here-document body

Seen outside the change by review round 8 of task read-escaped-code-marks (2026-12-21); the base commit has it.
