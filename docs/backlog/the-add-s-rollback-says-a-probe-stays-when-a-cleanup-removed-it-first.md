---
worth: later
where: src/lem/app/tasks/probes.py:undone
added: 2026-12-13
---
# The add's rollback says a probe stays when a cleanup removed it first

A task ends after git made the probe, lem land clean removes it through probes_gone.cleared, and undone then gets no-probe for its name and returns 'the probe it made stays' with a fix that sends the agent to a name the failed add never printed; the base says the same 'stays'.

Seen outside the change by review round 1 of task a-missing-probe-never-suggests-task-wide-removal (2026-12-13); the base commit has it.
