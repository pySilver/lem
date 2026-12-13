---
worth: later
where: src/lem/addons/proposals/review_sent.py:key_of
added: 2026-12-13
---
# a new state folder numbers the review's messages from 1 again under the same Inbox keys

key_of is lem-review-HASH-N with N from 1 again when review/sent.json is gone; after lem uninstall with its all choice and an install again in the same checkout, the next count takes the old review's key, the Inbox refuses that key with another body, and the pending entry blocks every later review, count and withdrawal of the repository

Seen in the change by review round 2 of task repository-review-one-message (2026-12-13), as a should over the bar.
