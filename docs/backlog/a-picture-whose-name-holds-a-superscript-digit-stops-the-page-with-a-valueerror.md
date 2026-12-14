---
worth: later
where: src/lem/model/task/media.py:rank
added: 2026-12-14
---
# A picture whose name holds a superscript digit stops the page with a ValueError

DIGITS splits on decimal digits only, so media/1²-after.png gives the part ²; '²'.isdigit() is True and int('²') raises ValueError, as media.others(['media/1²2.png'], media.BOARD) does on the base's code and front.proofs does for a pair media/1²-before.png, media/1²-after.png.

Seen outside the change by review round 1 of task artifacts-shows-one-map (2026-12-14); the base commit has it.
