---
worth: no
where: src/lem/board/pages/snapshot.py:tips_of
added: 2026-12-12
---
# A fetch that changes the settings on a base that only the default branch's file names leaves the board's version as it was

With main's team file naming release as the base and release's own file setting no branch.base, the effective base is None, so tips_of takes only origin/main into the board's version; a fetch that changes state.keep_days on origin/release reloads the settings but moves no version, and the open page keeps the old value; the base kept no origin copy in the settings' inputs at all.

Seen outside the change by review round 1 of task lighter-board-server (2026-12-12); the base commit has it.

Decided against: only a project whose base's own file leaves branch.base unset meets it
