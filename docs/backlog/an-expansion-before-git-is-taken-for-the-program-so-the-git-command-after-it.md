---
worth: later
where: src/lem/hooks/reach_bash.py:program_words
added: 2026-12-21
---
# an expansion before git is taken for the program, so the git command after it goes unread

a builder in the main checkout who writes ${x} git commit -m x, or echo "$(${x} git commit -m x)", with x empty: reach_bash.commands gives the program ${x} and no git command, at the base and at the tip, while Bash and zsh run the commit; it takes an expansion that is empty in front of a git command

Seen outside the change by review round 7 of task read-escaped-code-marks (2026-12-21); the base commit has it.
