---
worth: later
where: src/lem/app/landing/pr_placed.py:Shelf.put
added: 2026-12-06
---
# A notes line that names an item replaces the item's line that holds Jev's score

Jev reads docs/backlog/the-notes-keep-a-stale-link.md at 0.30 and a notes line under Filed in the backlog names that path: Shelf.put puts the notes line in place of the step's line that propose_marks.titled ended with Jev: 0.30, and propose_marks.ended gives the notes line no score, so the pull request shows none for the item

Seen outside the change by review round 2 of task jev-worth-before-the-last-review (2026-12-06); the base commit has it.

Unknown that settles the `later`: whether a pull request of a real task shows a `worth: no` item with no score; `docs/pull-request.md` promises the score on each such line, and the merge agent of jev-worth-before-the-last-review read the item over the bar (Jev: 0.83). It happens today: 7 of 106 tasks have notes lines that name item paths (that merge agent's count). Options: (a) `Shelf.put` keeps the step's score at the end of the notes line that replaces it, small; (b) nothing, the record keeps the score. Recommendation: (a).
