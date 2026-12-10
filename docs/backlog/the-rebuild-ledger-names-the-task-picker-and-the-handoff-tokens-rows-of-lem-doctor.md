---
worth: no
where: tests/ledger/ledger.py:DOCTOR_DETAILS
added: 2026-12-10
---
# The rebuild ledger names the task picker and the handoff tokens rows of lem doctor

`DOCTOR_DETAILS` in `tests/ledger/ledger.py` still describes the rows "task picker" ("Find the
agterm keymap chord that runs Lem's task picker.") and "handoff tokens" ("Read the token threshold
that compacts the task's session."), and `tests/ledger/fates/addons-flow.tsv` maps the cases of
`lem picker` to `unit.addons.flow.test_picker`. The task fewer-commands-first-packet-asks removed
both rows of `lem doctor`, the command `lem picker` and the compaction number. The ledger reads
the fixed commit `bf6d2836` (`REV`), where each of them was there.

Decided against: the ledger is the record of the rebuild at a fixed commit, true of that commit.
