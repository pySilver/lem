---
worth: no
where: src/lem/model/landing/bar.py
added: 2026-12-01
---
# The bar does not see a removed or renamed test file under Tests/ or NAME.Tests/

TEST_FILE is case-sensitive and knows only tests, test, spec, specs and __tests__: on the base a branch that deletes Tests/AppTests/OrderTests.swift is not named as a lowered bar

Seen outside the change by review round 1 of task test-line-holds-only-tests (2026-12-01); the base commit has it.

Decided against: no project known to use Lem keeps its tests in a capitalized Tests folder, so nobody meets it today
