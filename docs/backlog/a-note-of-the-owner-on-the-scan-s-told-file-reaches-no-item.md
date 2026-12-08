---
worth: no
where: src/lem/addons/proposals/note_items.py:ENTRY
added: 2026-12-08
---

# A note of the owner on the scan's told file reaches no item

A run of `/lem scan` files `scan of 2026-12-08 #1` in a repository, the reviewer passes it into an
item, and `lem scan tell` sends the owner one Inbox message with the told file
`~/.config/lem/scan/told/20261208T030000Z.md` attached. The owner writes a note on the heading of
that proposal in Plannotator and sends it. No read takes it: `lem proposals list` and the board's
look take notes only from the told sends of `lem proposals tell` in a repository's state folder
(`src/lem/addons/proposals/noting.py`), and the pattern of an item's note entries (`ENTRY` in
`src/lem/addons/proposals/note_items.py`) reads only `night of DATE #N` and `retro of DATE #N`. The
note reaches no item, and the next retro does not read it.

Decided against: decision 30 of the task global-scan-across-projects keeps it, and `docs/scan.md` and `docs/when-lem-needs-you.md` tell the owner that a note on the scan's file does not go to the item.
