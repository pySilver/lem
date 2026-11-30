---
worth: no
where: tests/journeys/test_server_handover.py:env
added: 2026-11-30
---
# A failed server journey prints a secret under a plain name into the check's output

The `env` fixture of `tests/journeys/test_server_handover.py`, and the same fixture of
`tests/journeys/test_server_slice.py`, returns `{**os.environ, "XDG_CONFIG_HOME": ...,
"LEM_SERVE": "off"}`. When a case that takes it fails, pytest prints the fixture's value in the
traceback, so the whole environment of the test goes into the check's output. The entry and
`isolate()` of `tests/conftest.py` remove each variable whose name has a secret word as one of its
parts (`levels.secret_name`), so `GH_TOKEN` or `CLAUDE_CODE_MESSAGING_TOKEN` no longer reaches it.
A secret under a plain name still does: with `DATABASE_URL=postgres://app:hunter2@db/app` in the
developer's shell, a failed case of either journey prints `hunter2`.

Seen by the builder of task check-output-holds-no-secret (2026-11-30), as the limit its plan's
first decision accepts.

Decided against: no test of Lem reads a secret under a plain name, and the cut by name was the owner's choice for this limit
