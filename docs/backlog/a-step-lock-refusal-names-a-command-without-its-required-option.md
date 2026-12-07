---
worth: no
where: src/lem/store/step_refusals.py:command
added: 2026-12-07
---
# A step lock refusal names a command without its required option

When another step holds a task's step lock, the refusal's fix says "wait for it to end, then run
COMMAND again", with COMMAND from `command`: the step's name, with the slug. For the steps
`land propose`, `land merge` and `task red-base`, that command lacks an option the command
requires (`--title` and `--notes`, `--by`, `--after` in `tests/unit/cli/tree.json`), so it is no
command a session can run as written. `leaf_takes` in `tests/unit/core/test_step_commands.py`
checks the flags and arguments of each step's command against the tree, but not the required
options, so its test passes. Seen outside the change by the build of task
review-rounds-stop-after-three (2026-12-07); the base commit has it.
Decided against: the session runs again the command it ran, with its options, and Click names any option it leaves out
