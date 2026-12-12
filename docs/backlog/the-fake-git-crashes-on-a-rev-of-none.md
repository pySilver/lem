---
worth: no
where: tests/fakes/git.py:ModelGit.resolve
added: 2026-12-11
---
# The fake git crashes on a rev of None

`ModelGit.resolve(where, None)` in `tests/fakes/git.py` raises `AttributeError` at
`rev.startswith("origin/")`, where real git refuses an unknown rev with its own words. A unit case
whose code under test passes `None` then fails on a crash of the fake, not on the refusal the code
would meet. The task suite-git-acts-and-cleanup saw it only under a mutation run; no caller passes
`None`, since the port types `rev` as `str`.

Decided against: only a mutation run meets it.
