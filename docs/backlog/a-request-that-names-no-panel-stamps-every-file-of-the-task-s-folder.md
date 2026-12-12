---
worth: no
where: src/lem/board/pages/stamps.py:opened
added: 2026-12-12
---
# A request that names no panel stamps every file of the task's folder

A request that names a task but no panel of it (a stream whose open names no address of a page)
takes the stamp of every file of the task's folder (`watched.task_files`), where a panel's own
stamp takes only the files it reads (`previews.watched`). For the folder of
`codex-can-drive-a-task-twin` in the measuring world of task lighter-board-server (3,407 files,
2026-12-12), that is 3,407 `stat` calls for each poll of such a stream.

Decided against: the board's own pages open their stream with the page's whole address (`at=`, `pages/address.py`), so the cost falls on no request they make.
