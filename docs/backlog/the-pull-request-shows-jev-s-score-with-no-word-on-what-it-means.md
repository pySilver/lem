---
worth: later
where: src/lem/app/landing/pr_notes.py
added: 2026-12-07
---
# The pull request shows Jev's score with no word on what it means

A pull request of a task lists an item under "Filed as not worth it" as "- `docs/backlog/the-notes-keep-a-stale-link.md`: the notes keep a stale link; Jev: 0.30". Nothing in the pull request says what Jev is, what the score measures, whether 0.30 is high or low, or that a score of 0.7 or more (`OVER_AT` in `src/lem/model/landing/propose_jev.py`) makes the step read the item again. The two personas of task notes-line-keeps-jev-score (developer, teammate) both asked what 0.30 means; the teammate called the number noise in a list he has to read. The experts of that task (decision 3) left the sentence out of its fast track as a second rule and asked for this item with `worth: later`.

Seen outside the change by the builder of task notes-line-keeps-jev-score (2026-12-07); the base commit has it.
