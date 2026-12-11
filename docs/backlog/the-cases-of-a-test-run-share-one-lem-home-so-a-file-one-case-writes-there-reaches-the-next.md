---
worth: no
where: tests/conftest.py:isolate
added: 2026-12-06
---
# The cases of a test run share one Lem home, so a file one case writes there reaches the next

`isolate` of `tests/conftest.py` points `HOME`, `XDG_CONFIG_HOME` and `TMPDIR` into one root for
the whole run of pytest (one for each xdist worker), not one for each case. Lem's home is under
`XDG_CONFIG_HOME`, so a `serve.json` that one case writes there stays for each
later case of the same worker. In the build of one-question-one-place, the builder of the plan's
read met a case that expects no board server and read the `serve.json` that an earlier case
wrote, so it passed or failed by the order of the run; the builder changed the case. A new case
that writes `serve.json` with no home of its own leaks the same way: `tests/unit/task/spaces.py`, `workspace`, gives a case a checkout and no home.

Decided against: no case fails by it today, and each case that writes the home can take one of its own.
