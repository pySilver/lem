---
worth: later
where: src/lem/model/landing/checks_red_mask.py:digest
added: 2026-12-19
---
# Lem's own runner prints the cases in the order they end, so every rerun of a criterion's test is new output

The owner of a Lem task whose criterion's test has more than one case meets it on every clean rebase whose checks run again: tests/__main__.py prints its ok lines in the order the workers end, so the masked digest differs and a short read starts, and a rerun on an open pull request's own tip writes not green on GitHub; the records of skipped-test-voids-review show it (criterion-1.1 and 4.1 branch logs, one command, equal when sorted); no false green follows, only a read and a wait.

Seen in the change by review round 2 of task skipped-test-voids-review (2026-12-19), as a should over the bar.
