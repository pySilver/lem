---
worth: no
where: src/lem/addons/scan/counting.py:spots_of
added: 2026-12-11
---
# A scan finding in a here transcript that shaped two tasks counts for the last task only

The owner shapes footer-says-terms here, its shape ends, and in the same Claude Code session he
shapes export-holds-gift-note here too. The scan's claim lists that one transcript twice, once
for each task, each with its own `since` and `until` (`addons/scan/windows.py`). `spots_of` in
`src/lem/addons/scan/counting.py` maps each pair of a checkout and a transcript's path to one task,
so the second entry wins: a correction he gave in the interview of footer-says-terms counts as one
of export-holds-gift-note. A hit carries no moment, so it cannot be split by window there.

Decided against: it moves a count of the scan from one task to another, and a proposal of the scan
goes to a reviewer before the owner sees it.
