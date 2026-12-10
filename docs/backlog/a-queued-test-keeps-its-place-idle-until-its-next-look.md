---
worth: no
where: src/lem/app/landing/checks_gate.py:Gate.looked
added: 2026-12-10
---
# A queued test keeps its place idle until its next look

On 2026-12-09 from 00:38:44 to 01:00:16 UTC, 12 to 21 runs waited for one test place. The task
report `reports/08-line-order.md` records 229 seconds across 30 short gaps after the place came
free. The gate still waits 15 seconds between looks for a test place. It does not get a signal
when a run frees that place.

Decided against: each wait stays within the poll interval. The study found no run out of order.
