---
worth: later
where: tests/unit/landing/test_base_rebuild.py:test_a_stop_of_the_landing_during_a_command_ends_its_group_and_then_the_landing
added: 2026-12-05
---

# A stop of the landing case goes red when the shell notes its stopped sleep

The case `test_a_stop_of_the_landing_during_a_command_ends_its_group_and_then_the_landing[term]` of `tests/unit/landing/test_base_rebuild.py` runs `sleep 30 & echo $! > child; wait` under `rebuild_run.ran`, sends SIGTERM to the landing, and compares the whole text of `rebuild.log` with `$ COMMAND\nstopped by signal 15\n`. When `/bin/sh` reaps its background `sleep 30` before its own SIGTERM ends it, it writes its job notice (`/bin/sh: line 1: 84160 Terminated: 15          sleep 30`) into the log between the two lines, and the case fails though nothing of the rebuild broke. Its sibling case `test_a_stop_while_the_command_starts_ends_its_group_once_it_is_known` went red this way in the landing check of the task fewer-lem-commands on 2026-12-05, a red that opened a task of its own; the task stopped-shell-test-race made that case take the notice out with `without_notice` of `tests/unit/landing/shell_notice.py`, and this case can do the same.

Seen outside the change by the builder of task stopped-shell-test-race (2026-12-05); the base commit has it.
