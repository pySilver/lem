---
worth: later
where: src/lem/app/tasks/issues/tick_due.py:mine
added: 2026-12-14
---
# A new feature of a freed name edits the old feature's parts comment on a shared issue

The feature old-feature has its parts comment on issue 12, whose last line is `lem: old-feature parts`. The prune deletes the task old-feature whole after `state.keep_days`, which frees its name. A new feature gets the name old-feature on the same issue 12. Its tick calls `mine`, which finds a comment by its last line `lem: NAME parts` alone, so it edits the old feature's comment with the new feature's parts, and the old text is lost.

Seen outside the change by the polish pass of task ended-task-goes-whole-after-keep-days (2026-12-14); the wipe of that task makes a freed name possible, and Jev read the defect over the bar at 0.84.
