---
worth: no
where: src/lem/hooks/load_fence.py:levels_of
added: 2026-12-11
---
# The load fence holds test runs on a machine file the app refuses by a range or an unknown key

with [load] start = -5 or [load] slot = 1 in Lem's home machine.toml, which the app refuses, the hook holds every test run of a task's agent and offers lem fence, which then refuses with the file's fault

Seen outside the change by review round 1 of task new-suite-from-the-merged-list (2026-12-11); the base commit has it.

Decided against: only a hand edit of machine.toml that every lem command already refuses meets it, and that refusal names the key
