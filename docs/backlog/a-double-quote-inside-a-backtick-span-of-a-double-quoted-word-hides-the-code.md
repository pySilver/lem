---
worth: later
where: src/lem/hooks/shell_parts.py:ended
added: 2026-12-21
---
# a double quote inside a backtick span of a double-quoted word hides the code after it

a builder in the main checkout who writes echo "a `cd "/main" && git commit -m x`" or echo "a `echo "x"; lem land merge S --by owner`": TOKEN ends the outer word at the inner quote, ended runs the span to the end of that word and the rest is plain text, so reach_bash.commands gives only cd and in_his_name is False, at the base and at the tip, while Bash and zsh run the hidden command (an inert form printed AaHIDDEN6B in both); it takes a git change or an owner's command after an inner double-quoted word inside one quoted backtick span

Seen outside the change by review round 5 of task read-escaped-code-marks (2026-12-21); the base commit has it.
