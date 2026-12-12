---
worth: later
where: src/lem/model/landing/polish.py:frozen
added: 2026-12-12
---
# A base that moves a criterion test's file stops a polish pass with commits

A task's criterion 2 has the test line `` `sh tests/seats.sh` in `tests/seats.sh` `` in its plan.
Before the polish pass starts, the landing's rebase brings a commit of `main` that renames
`tests/seats.sh` to `tests/seats/default.sh`. The pass commits a fix of a comment, and
`lem land polish SLUG --done` runs the criteria: `checks_red_places.laid` refuses `criteria`
with "criterion 2: 'tests/seats.sh' is not a file on the branch" before any test runs, so no run
is red and no test is named as broken by the base. A builder changes the test line to
`tests/seats/default.sh`, and the next `--done` refuses that change of the plan as `frozen`
(`polish.frozen`: the plan's change is not files added to the line of a named test). No command
lets the landing go on. After the pass, the checks' repair builder changes the line as today,
since only `--done` reads the freeze. No landing of record met this case; the plan of
base-broken-criteria-tests-get-repaired left it out of its change ("Out of the change") and
named this item.
