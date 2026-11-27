---
worth: no
where: tests/browser/site_server.py:served
added: 2026-11-28
---
# pyrefly warns that the site test server's context manager returns an Iterator

`.venv/bin/pyrefly check tests/browser/site_server.py` warns at `served`, the `@contextmanager`
that returns `Iterator[str]`: "Annotating the return type as `-> Iterator[Foo]` with
`@contextmanager` is deprecated. Use `-> Generator[Foo]` instead." It ends with
`0 errors (1 warning)`, so the gate passes. The file is new in the task
docs-light-and-dark-schemes and is a criterion's test file, which the polish pass may not change.

Decided against: a warning the gate passes; only a reader of the code meets it.
