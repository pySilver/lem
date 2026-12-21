---
worth: later
where: src/lem/hooks/shell_parts.py:closed
added: 2026-12-21
---
# the last ) of a word stretches the $(...) text into plain text, and a valid line is refused

a lead who moves a task with --line "$(date) (see \`owner's guide\`)" gets the refusal "Lem cannot read the line", at the base and at the tip, since the code read runs from date to the last ) and meets the apostrophe; he loses one try and writes the line again

Seen outside the change by review round 1 of task read-escaped-code-marks (2026-12-21); the base commit has it.
