---
worth: later
where: src/lem/addons/proposals/noted_items.py:item_heads
added: 2026-12-15
---
# A bad date in an item of docs/backlog stops the Inbox look

notes_open.undecided now reads each head of docs/backlog through heads.head_of, which catches only YAMLError; added: 2026-02-30 raises ValueError, which inbox/notes.step does not catch, so workspace.tick stops before picks.step and the owner's Keep and Drop picks are not taken

Seen in the change by review round 2 of task backlog-counts-only-its-folder (2026-12-15), as a should over the bar.
