---
worth: later
where: src/lem/hooks/shell_parts.py:TOKEN
added: 2026-12-21
---
# a double quote inside a quoted $(...) ends the outer word, so the code after the inner quoted word goes unread

a builder in the main checkout who writes echo "$(cd "/main" && git commit -m x)" or echo "$(printf "%s" a; lem land merge S --by owner)": the tokenizer ends the outer word at the inner quote, so reach_bash.commands gives only echo and printf and in_his_name is False, at the base and at the tip, while Bash and zsh run the hidden command; it takes a git change or an owner's command after an inner double-quoted word inside one quoted substitution

Seen outside the change by review round 4 of task read-escaped-code-marks (2026-12-21); the base commit has it.
