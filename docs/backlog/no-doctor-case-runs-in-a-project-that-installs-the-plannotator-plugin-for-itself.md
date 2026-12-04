---
worth: no
where: tests/unit/settings/doctor/stage.py:Stage.work
added: 2026-12-04
---
# No doctor case runs in a project that installs the Plannotator plugin for itself

`Stage.work` is the folder of each `lem doctor` call of `tests/unit/settings/doctor/`, and it is
in no repository. So no case runs `lem doctor` inside a project whose own Claude Code settings
install the Plannotator plugin, and the row of `cli/doctor/plannotator_plugin.py` is tested only
for an install of the user's scope. Seen by the builder of task 3 of questions-on-plannotator.
Decided against: only a reader of the tests meets it
