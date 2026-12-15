---
worth: later
where: src/lem/addons/proposals/planning.py:passed_items
added: 2026-12-15
---
# Release 0.4.33 cannot drop the Keep's copy, because the day record now names docs/backlog

The day record's Passed.item_path now names docs/backlog/NAME; the 0.4.33 board lists the copy .lem/state/backlog/NAME with a drop command, and its drop_records.with_drop needs entry.item_path == path, so lem proposals drop refuses with item-unrecorded on a return to the release before

Seen in the change by review round 2 of task backlog-counts-only-its-folder (2026-12-15), as a should over the bar.
