---
worth: no
where: src/lem/board/views/folder.py:listed
added: 2026-12-12
---
# folder.listed and folder.room have no caller in the app

`folder.listed` and `folder.room`, which list every file of a task folder with its size and time,
have no caller in `src` since the panel takes the names of a task's files from `folder_names.py`
(task lighter-board-server, 2026-12-12, its decision 59). Only the test helper
`tests/unit/board/views/afternoon.py` calls `listed`.

Decided against: only a reader of the code meets it.
