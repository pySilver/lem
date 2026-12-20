---
worth: later
where: tools/board-kit/controllers/time.js
added: 2026-12-20
---
# the Timeline's tooltip gives a moment in the browser's zone, not the Mac's

an owner who opens the board of his Mac in Warsaw from a phone set to UTC points at the December event of a task's Timeline; the tooltip, formatted in the browser from Unix milliseconds, says 06:19:00 while the chart and the event row say 07:19; with the phone in the Mac's zone both agree, so only a browser in another zone than the Mac sees it

Seen outside the change by review round 2 of task show-local-board-facts (2026-12-20); the base commit has it.
