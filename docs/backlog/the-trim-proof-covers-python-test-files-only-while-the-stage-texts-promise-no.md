---
worth: later
where: src/lem/model/landing/trim_lines.py:parsed
added: 2026-12-11
---
# The trim proof covers Python test files only, while the stage texts promise no new round in every project

tests_trimmed returns False for a test file that does not parse as Python, also for a whole-file deletion, so a JavaScript project pays a new round for each trim, and a trim named by round 2 leaves the request not green

Seen in the change by review round 2 of task tests-only-for-a-break-worth-catching (2026-12-11), as a should over the bar.
