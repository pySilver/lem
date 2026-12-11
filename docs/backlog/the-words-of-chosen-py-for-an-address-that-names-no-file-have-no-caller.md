---
worth: no
where: src/lem/board/views/artifacts/chosen.py:missing
added: 2026-12-11
---
# The words of chosen.py for an address that names no file have no caller

The function `missing` of `src/lem/board/views/artifacts/chosen.py` gives the words of the panel
for an address of the tab Artifacts that names no file of the task ("The task X has no file
'Y'."). No module of `src/` calls it: the tab imports only `chosen_of` from that module, and the
`missing` of `src/lem/board/views/panel/panel.py` is another function. The module's docstring
still names those words as a part of what it gives. The task artifacts-tab-rethought found it on
2026-12-11; it had no caller before that task.

Decided against: only a reader of the code meets it.
