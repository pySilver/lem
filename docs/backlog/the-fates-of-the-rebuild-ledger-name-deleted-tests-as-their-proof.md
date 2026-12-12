---
worth: no
where: tests/ledger/fates
added: 2026-12-11
---
# The fates of the rebuild ledger name deleted tests as their proof

`tests/ledger/fates/land-checks.tsv` names
`unit.landing.test_bar.test_a_lowered_bar_the_review_does_not_hold_is_a_reason_on_both_tracks`
as the proof of 34 rows, and `land-review.tsv`, `land-propose.tsv` and `land-base.tsv` name other
tests of `tests/unit/landing/test_green.py`, `test_review.py` and `test_carry.py`. The task
suite-green-and-proof deleted those tests, each with the new case of `tests/unit/landing/green/`
that holds its assertions, as the suite's deletion of 2026-12-08 deleted many more that the fates
name. `python3.14 -I -B tests/ledger/check.py --step land-checks --results RESULTS` then finds no
result line for those names. No test and no level reads the fates: the ledger is the record of the
rebuild, read from the fixed commit `bf6d2836`.

Decided against: only a reader of the finished rebuild's ledger meets it
