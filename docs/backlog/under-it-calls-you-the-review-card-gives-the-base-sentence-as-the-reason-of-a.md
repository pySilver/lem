---
worth: later
where: src/lem/board/views/panel/review.py:review
added: 2026-12-07
---
# Under "it calls you", the review card gives the base sentence as the reason of a merge read that the landing rule gives to the owner

export-notes with branch.land = "owner" and the reply "Verdict: merge. The checks and the review cover the change." with "Base: safe. The one commit that moved touches only the wake duties.": the card says "The merge review · it calls you" with the base sentence as its reason, while the row of Waits for you gives the landing rule; the base has the same code path (why=read.why of the recorded read)

Seen outside the change by review round 2 of task merge-question-gives-the-verdict-reason (2026-12-07); the base commit has it.
