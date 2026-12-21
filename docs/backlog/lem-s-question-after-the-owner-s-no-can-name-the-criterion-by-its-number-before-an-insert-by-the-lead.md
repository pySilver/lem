---
worth: later
where: src/lem/app/asks/change_follow.py:followed
added: 2026-12-20
---
# Lem's question after the owner's No can name the criterion by its number before an insert by the lead

The owner's help on breaker 1 changes criterion 2 (change 3), and Lem asks his Yes or No. He answers No. `change_follow.followed` reads the record under the task's lock of asks, and `stored_follow` drafts and stores the question "Criterion 2 says again: ... What should it say instead?" with the number that `change_back.backed` takes from that read. Between that read and the write, the lead records a new criterion 1 (`lem decisions criterion`, `criterion.recorded`), which takes no lock of asks. The write (`writing.committed`) reads the record again, and `change_back.answered` records the change back as criterion 3, from `asked_change.standing` at that moment. The owner then gets a question about criterion 2, which is now another criterion, while the change back, the Criteria overview and the pull request say criterion 3. The window is one write long, and no record shows it yet.
