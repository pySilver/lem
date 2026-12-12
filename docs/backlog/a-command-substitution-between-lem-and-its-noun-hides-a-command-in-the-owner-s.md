---
worth: no
where: src/lem/hooks/reach_bash.py:in_his_name
added: 2026-12-12
---
# A command substitution between lem and its noun hides a command in the owner's name from the reach rule

in_his_name("lem --repo $(pwd) land answer gift-note-in-export --round 3 repair --typed Yes.") is False, and with backticks too, while the same line with "$(pwd)" quoted is True

Seen outside the change by review round 1 of task every-agent-held-to-owner-word (2026-12-12); the base commit has it.

Decided against: no text of Lem writes an argument of lem with a substitution, and each helper's rules forbid the command itself
