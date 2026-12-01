---
worth: no
where: src/lem/hooks/test_runs.py:test_start
added: 2026-11-30
---
# A serial test given to lem serial as one quoted word escapes the load fence

At a load of 118 with `checks.tests = [".venv/bin/python -I -B tests"]`, a builder runs
`lem serial -- '.venv/bin/python -I -B tests --level browser'`, the test as one quoted word. The
load fence splits the part into words and finds `lem serial -- WORD`, whose one word does not begin
with the entry's words, so it calls the part no test run, and the test starts at once at the high
load. The landing's own `checks_run.serial_of` passes a command of `checks.serial` to `lem serial`
the same way, as one word, but it runs inside Lem's landing, after the load gate, and through no
Bash call of an agent, so the fence never reads it. The plan talk of the task (question 6 of
`docs/plans/2026-11-30-load-fence-on-test-commands.md`) left the split of a one-word tail out.

Seen by the builder of task load-fence-on-test-commands (2026-11-30).

Decided against: no brief writes the quoted form, and a run that escapes starts as every test run started before the fence
