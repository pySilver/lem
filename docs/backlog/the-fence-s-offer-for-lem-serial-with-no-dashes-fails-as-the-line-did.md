---
worth: no
where: src/lem/hooks/test_runs.py:test_start
added: 2026-11-30
---
# The fence's offer for lem serial with no dashes fails as the line did

At a load of 118 with `checks.tests = [".venv/bin/python -I -B tests"]`, a builder runs
`lem serial .venv/bin/python -I -B tests --level browser`, with no `--` after `serial`. The load
fence offers `lem serial lem fence -- .venv/bin/python -I -B tests --level browser`. Click's parser
of `lem serial` takes the first `--` as its own end of options, so `lem fence` gets
`.venv/bin/python -I ...` with no `--`, and its own parser refuses `-I` as an unknown option. The
line the builder wrote fails the same way without the fence: `lem serial` refuses `-I` as its own
unknown option.

Seen by the builder of task load-fence-on-test-commands (2026-11-30).

Decided against: the line fails the same way without the fence, and every brief writes `lem serial -- COMMAND`, which the fence offers as `lem serial -- lem fence -- COMMAND`
