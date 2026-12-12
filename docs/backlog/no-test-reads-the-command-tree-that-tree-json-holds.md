---
worth: no
where: tests/unit/cli/shapes.py
added: 2026-12-12
---
# No test reads the command tree that tree.json holds

The docstring of `tests/unit/cli/shapes.py` says that `test_tree.py` builds the shape of the
command `lem` again and compares it with `tests/unit/cli/tree.json`, so that a new verb fails until
the file is written again. `tests/unit/cli/test_tree.py` now checks only the version guard, and
nothing calls `shapes.written` or reads `tree.json`. The branch of first-read-starts-with-the-checks
adds the verb `lem land early`, `tree.json` stays without it, and no test fails.
Decided against: only a reader of the tests meets it
