---
worth: later
where: src/lem/app/landing/checks_output.py:waited
added: 2026-12-10
---
# A hung command of a landing's checks holds its place with no time limit

A command of a landing's checks runs through `checks_output.waited`, which calls `proc.wait()`
with no timeout. When a check of the project hangs (a test waits for a server that never
answers), the landing holds its place of the landings (`load.slots`, default 2) with no end. A
run that waits for a landing's place waits behind it, and the board starts no queued task while
that run waits, for hours. The task hung-test-run-frees-its-place gave a time limit of 30
minutes only to the test runs an agent starts with `lem fence` or `lem serial`; its decision 4
left the landing's own checks without a limit.
