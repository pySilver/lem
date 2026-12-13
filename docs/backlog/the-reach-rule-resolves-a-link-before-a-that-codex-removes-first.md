---
worth: no
where: src/lem/hooks/where.py:resolved
added: 2026-12-13
---
# The reach rule resolves a link before a .. that Codex removes first

for the patch path /tmp/../Users/Silver/Projects/GitHub/lem/x, os.path.realpath gives /private/Users/Silver/Projects/GitHub/lem/x, outside the main checkout, so the rule lets it through, while Codex removes tmp and .. by text first and writes /Users/Silver/Projects/GitHub/lem/x

Seen outside the change by review round 2 of task codex-seats-must-fix-left-open (2026-12-13); the base commit has it.

Decided against: an agent writes the paths Lem gives it; only a path built with a link and a .., which no run was seen to write, slips past
