---
worth: no
where: src/lem/app/landing/pr_results.py:bar_line
added: 2026-12-11
---
# The results count a lowered bar's places while the bar's part lists its files

A branch deletes 1,667 tests from 168 files, and the review lists one entry of `bar` for each
deleted test. The results of the pull request say that the bar is lowered in "1667 places"
(`bar_line` counts the entries), while the bar's part under the checks lists the 168 files, each
once with its count. The count is true, since a place is one entry of the review's list, but the
owner reads one fact in two units.

Decided against: both counts are true, and the bar's lines give each file's count beside them
