---
worth: no
where: tests/unit/landing/releases.py
added: 2026-12-11
---
# Two helper modules of the landing's unit tests are imported by no test

`tests/unit/landing/releases.py` and `tests/unit/landing/uncovered_story.py` are imported by no
file: `git grep -w` for `releases` and for `uncovered_story` under `tests/` finds no import of
either, on the branch of suite-green-and-proof and on its base. The tests that used them went with
the suite's deletion of 2026-12-08. A reader who looks for the cases of a release's record or of an
uncovered story finds the helpers and no case; the task that writes the landing's cases of that
area takes them up again or removes them.

Decided against: only a reader of the code meets it
