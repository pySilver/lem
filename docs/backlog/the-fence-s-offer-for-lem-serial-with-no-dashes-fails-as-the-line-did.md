---
worth: no
where: src/lem/hooks/test_runs.py:test_start
added: 2026-11-30
---
# The fence's offer for lem serial with no dashes fails as the line did

At a load of 118 with `checks.tests = [".venv/bin/python -I -B tests"]`, a builder runs
`lem serial .venv/bin/python -I -B tests --level browser`, with no `--` after `serial`. The load
fence offers `lem fence -- lem serial .venv/bin/python -I -B tests --level browser`. Click's parser
of `lem fence` takes that `--` as its own end of options and runs `lem serial .venv/bin/python -I
...` after the load wait, and the parser of `lem serial` refuses `-I` with "No such option '-I'"
and exit 2. The line the builder wrote fails the same way without the fence.

Seen by the builder of task load-fence-on-test-commands (2026-11-30).

Decided against: the line fails the same way without the fence, and every brief writes `lem --repo DIR serial -- COMMAND`, which the fence offers as `lem fence -- lem --repo DIR serial -- COMMAND`
