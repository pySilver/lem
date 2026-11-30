---
worth: no
where: src/lem/app/landing/base_after.py:after
added: 2026-11-30
---
# A rebase's left-out commits never reach the record

nothing sets After.left_out, so base.judged always writes unshown_commits=() and why_unshown never names a commit: a clean rebase that skips a task commit whose patch the base added and then removed names only the differing path, with no commit

Seen outside the change by review round 1 of task built-file-conflict-runs-its-build (2026-11-30); the base commit has it.

Decided against: the unshown path still stops the carry and names where the tree differs; only the hint that names the commit is missing
