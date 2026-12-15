---
worth: later
where: src/lem/addons/proposals/planning.py:passed_items
added: 2026-12-15
---
# Release 0.4.34 cannot drop the Keep's copy, because the day record now names docs/backlog

For an item that the Keep of the release after 0.4.34 wrote, the day record's Passed.item_path names docs/backlog/NAME; the 0.4.34 board lists the copy .lem/state/backlog/NAME with a drop command, and its drop_records.with_drop needs entry.item_path == path, so lem proposals drop refuses with item-unrecorded on a return to the release before. An item that the Keep of 0.4.34 wrote, and that the board's look then moved into docs/backlog, keeps .lem/state/backlog/NAME in its day record, so 0.4.34 still drops its copy.

Seen in the change by review round 2 of task backlog-counts-only-its-folder (2026-12-15), as a should over the bar.
