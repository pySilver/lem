---
worth: later
where: src/lem/app/landing/propose_items.py:item_at
added: 2026-12-22
---
# an item filed at the path of a base item that the branch removed is left out of the items the branch adds

The owner of a task that removes a backlog item meets it when the review then sees another defect whose title gives that same file name. `lem land file` writes the new item there, and `item_at` takes no path that the merge base holds, so the pull request's list and the merge brief's `filed` do not name it as added (read in the code, not run). It needs two different defects with one title, and the diff still shows the file.

Seen outside the change by review round 1 of task jev-raises-only-recorded-use (2026-12-22); the base commit has it.
