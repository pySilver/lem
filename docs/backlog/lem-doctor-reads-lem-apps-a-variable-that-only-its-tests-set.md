---
worth: no
where: src/lem/cli/doctor/look.py:looked
added: 2026-12-08
---
# lem doctor reads LEM_APPS, a variable that only its tests set

`looked` of `src/lem/cli/doctor/look.py` reads `LEM_APPS`, an absolute path, and the browser row
then looks for Google Chrome and Chromium in that folder in place of `/Applications`. Only
`tests/unit/settings/doctor/stage.py` and `tests/unit/settings/doctor/test_command.py` set it,
and no page of `docs/` or text of `skills/` names it: a developer who sets `LEM_APPS=/tmp/apps`
gets a browser row that looks in `/tmp/apps`, with nothing that says why. `Look.apps` is a field
a test can replace, as `brews` is, but `test_command.py` runs `lem doctor` as a program, where
only the environment reaches it; without the variable that case would run the `--version` of the
Google Chrome in the developer's own `/Applications`. Found by review 2 of
explainer-at-each-approval (nit 1).

Decided against: no developer sets the variable, so only a reader of the code meets it.
