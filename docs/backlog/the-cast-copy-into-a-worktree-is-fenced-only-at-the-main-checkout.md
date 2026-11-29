---
worth: no
where: src/lem/addons/cast/setup.py:init
added: 2026-11-28
---
# The cast copy into a worktree is fenced only at the main checkout

While the test entry sets `LEM_TEST_ROOT`, `addons/cast/setup.py::init` copies the shipped cast
into `.lem/personas` of the active worktree, whose path comes from `git rev-parse
--show-toplevel`, but the fence checks only the main checkout. A case run from a worktree whose
main checkout is inside the run's root and whose own folder is outside it (one made with
`git worktree add /tmp/elsewhere`) would get the cast copied into `/tmp/elsewhere/.lem/personas`
with no trip. No test makes such a worktree today.

Decided against: only a test that puts a worktree outside the run's root meets it, and none does.
