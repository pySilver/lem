---
worth: no
where: tests/model/landings.py:facing_worlds
added: 2026-12-11
---
# The property test of a merge's destination never draws a protected base or another head

The kept property test
`test_a_merge_goes_only_through_the_open_request_at_the_proposed_tip_lem_pushed` of
`tests/model/test_merge.py` asserts that a merge goes only into an unprotected base and only at
the proposed head, over worlds drawn by `facing_worlds` and `rules` of `tests/model/landings.py`.
With the guard of a protected base removed from the merge's decision, or with the check of the
pull request's head left out, one run of it (300 draws, a fixed seed) stayed green on 2026-12-09,
in task suite-merge: the draws never give a protected base or another head. The unit cases of
`tests/unit/landing/test_merge_evidence.py` hold both rows today, so the property test claims
more than its draws reach, and no merge goes through.

Decided against: only a reader of the tests meets it, and the unit cases hold both rows.
