---
worth: later
where: src/lem/board/pages/viewer.py:asking
added: 2026-12-13
---
# a page made before a change of summer time shows one hour off

the board formats every moment at the fixed offset of the request's moment, so a row made on December 6 at 06:19 UTC shows 08:19 in Warsaw in July; the base does the same for each file's time

Seen outside the change by review round 1 of task one-current-explainer-on-the-panel (2026-12-13); the base commit has it.
