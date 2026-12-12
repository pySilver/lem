---
worth: later
where: tests/unit/store/test_release_pair.py:changed
added: 2026-12-10
---
# The record shape guard rejects removal after the compatibility release

The guard rejects a removed declaration such as went_on even after the previous release stopped writing the key, because each snapshot includes every declared key.

Seen in the change by review round 2 of task suite-task-record (2026-12-10), as a should over the bar.
