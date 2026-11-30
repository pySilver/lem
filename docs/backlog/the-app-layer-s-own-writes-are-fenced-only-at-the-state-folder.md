---
worth: no
where: src/lem/app/tasks/setup.py
added: 2026-11-28
---
# The app layer's own writes are fenced only at the state folder

While the test entry sets `LEM_TEST_ROOT`, the writes of the app layer that open their file
themselves are fenced only at the state folder (`places.workspace`, `state_of`, `guard.writable`),
not on the resolved path they write. Among them: `app/landing/review_archive.py` (the mkdir and
rename of `tasks/SLUG/reviews`), `app/tasks/setup.py` (`setup.log`), `app/tasks/goes_on.py` and
`carry.py` (a new task's `brief.md` and carried files), `app/decisions/breaker.py`,
`board/boards.py` (the demo marker), `addons/cast/person.py`, `source.py` and `setup.py`,
`addons/experts/folders.py`, `addons/proposals/days.py`, `verdicting.py` and `dropping.py`,
`addons/naps/folder.py`, `addons/corrections/queue.py` and `worker.py`, and
`store/reviewer_items.py`. Not each write of these files is open: `addons/proposals/days.py` makes
its folder itself and writes the file through `files.write_whole`, which passes the fence. A case
whose scratch state holds a link, `tasks/fix-login -> /tmp/elsewhere`, would have `setup.log`
written into `/tmp/elsewhere` with no trip. The kernel's writers and the store's own opens fence
the resolved path, so a link carries none of their writes out. The cases of
`tests/unit/core/test_guard.py` make such links to a folder outside the run's root (`state/tasks`,
`state/tasks/fix-the-login`, `state/locks`), and call only the kernel's writers and the store's.

Decided against: only a test that hands a folder linked out of the run's root to one of these writers meets it, and none does.
