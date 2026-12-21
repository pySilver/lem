---
worth: later
where: src/lem/hooks/reach_bash.py:inner
added: 2026-12-21
---
# the second shell behind a wrapper the hook does not know goes unread

a builder in the main checkout who writes nice bash -c "git push", sudo bash -c "git push" or xargs sh -c "git push": reach_bash.commands gives only the wrapper's command, at the base and at the tip, while the shell runs the push; the base refused the form with escaped backticks only for the escaped text; it takes a git change in a shell started by such a wrapper

Seen outside the change by review round 8 of task read-escaped-code-marks (2026-12-21); the base commit has it.
