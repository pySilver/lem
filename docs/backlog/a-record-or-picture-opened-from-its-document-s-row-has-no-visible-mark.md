---
worth: later
where: src/lem/board/views/artifacts/rows.py:link_of
added: 2026-12-14
---
# A record or picture opened from its document's row has no visible mark

Open reviews/review-1.json from the row of reviews/review-1.md: link_of sets current and the link gets aria-current, but it keeps the class a-rec and board.css styles only .a-rec.sel, which nothing sets

Seen outside the change by review round 1 of task artifacts-shows-one-map (2026-12-14); the base commit has it.
