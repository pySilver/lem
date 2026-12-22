---
worth: later
where: src/lem/model/landing/items.py:holds
added: 2026-12-22
---
# a run with a carriage return is filed twice when two rounds see it

A person who reads the backlog meets two items of one defect when a review writes the run with a CRLF line break and a second round repeats it before `lem land file` runs. The item's text is read back with LF and the finding keeps CRLF, so the second sighting does not match the planned item and gets a longer file name (run on the base commit at 0.92: two writes, and one write with LF). Both items are visible in the pull request, and one is deleted by hand.

Seen outside the change by review round 1 of task jev-raises-only-recorded-use (2026-12-22); the base commit has it.
