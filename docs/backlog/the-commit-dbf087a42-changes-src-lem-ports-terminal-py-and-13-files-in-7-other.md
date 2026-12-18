---
worth: later
where: src/lem
added: 2026-12-18
---
# the commit dbf087a42 changes src/lem/ports/terminal.py and 13 files in 7 other top-level folders of src/lem

Criterion 4 says each commit on the branch changes only one top-level folder of src/lem, so a reviewer reads one folder at a time; the commit dbf087a42 (docs(lem): remove the 14 pointers to surfaces.md and notes/*.md) changes adapters, app, board, cli, hooks, kernel, model and ports, and each of the branch's other 50 commits changes one folder; the repair: the commits since 7b9f9ec50 rewritten as one docs(FOLDER) commit for each folder, with the fix of the first must-fix in the commit of app, by a rebase with --no-update-refs

A must-fix of the change of task cut-the-docstrings, which review round 3 found (2026-12-18); the owner chose to merge the change with it open, filed as this item.
