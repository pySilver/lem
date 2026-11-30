---
worth: no
where: src/lem/cli/doctor/machine_rows.py:load_row
added: 2026-11-30
---
# The doctor's load gate row names only a landing's checks

On a machine with `load.start = 40` in `~/.config/lem/machine.toml`, `lem doctor` prints the row
"load gate" with "used for: the checks of a landing start only while the machine's load average is
below the number set for this machine" (`LOAD_USED_FOR`). The same number also holds a test run of
a task's agent (the load fence, `checks.tests`), which the row does not say. With `load.start = 0`
its `gate_said` says "the checks of every landing start at once, whatever the load", and a test run
of a task's agent then starts at once too, which it does not say either. The row "test commands"
beside it names the fence and `load.start`.

Seen by the builder of task load-fence-on-test-commands (2026-11-30).

Decided against: each sentence of the row is still true, and the row beside it says what the fence holds
