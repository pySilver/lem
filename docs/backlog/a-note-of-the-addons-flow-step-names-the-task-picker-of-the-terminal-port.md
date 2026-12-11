---
worth: no
where: docs/plans/2026-11-25-lem-built-again/notes/addons-flow.md
added: 2026-12-10
---
# A note of the addons flow step names the task picker of the terminal port

The note says "`Terminal.picker` takes `PickRow` values. The agterm adapter sends a JSON array of
`{id, label, subtitle}` and gives the id the owner picked", and names
`src/lem/addons/picker/picking.py` as the place of the ruling "A chord opens a list of the tasks".
The task fewer-commands-first-packet-asks removed `Terminal.picker`, `PickRow`,
`src/lem/addons/picker/` and that ruling's line in `docs/rulings/history.md`.

Decided against: a note of a finished step of 2026-11-25, true of its day; a plan keeps its history.
