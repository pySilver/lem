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
`store/reviewer_items.py`. A case whose scratch state holds a link, `tasks/fix-login ->
/tmp/elsewhere`, would have `setup.log` written into `/tmp/elsewhere` with no trip. The kernel's
writers and the store's own opens fence the resolved path, so a link carries none of their writes
out. No test makes such a link today.

Decided against: only a test that links its scratch state out of the run's root meets it, and none does.
