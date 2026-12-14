"""The round of the owner's repair at the merge in the pull request (criterion 6 of
`docs/plans/2026-12-14-owner-repair-at-the-merge-gets-its-review.md`, task 4): the review part
lists, after the rounds before it, the round that read his repair, with the commit it read, his
words and what it found ("no must-fix"); the results of the body name that round too, beside a newer one.

The story is the one of criterion 1: rounds 1 and 2 read the tip he asked to repair, `TIP`, he
answered the merge call with Repair, and round 3 read the builder's commit `REPAIRED` with no
must-fix. A line is checked by the values it must carry (the round's number, the commit and his
words), never by its words."""

import re

from msgspec.structs import replace

from lem.app.landing import pr_results, pr_reviews
from lem.records.landing.review import Counts
from unit.landing.owner_repairs import REPAIRED, WHAT, repair, repaired
from unit.landing.test_owner_repair_round import at, attempt, landing_of, reviewed
from unit.landing.worlds import REVIEWED

SHORT = REPAIRED[:9]


def test_the_round_of_his_repair_names_its_number_commit_and_his_words() -> None:
    """Round 3 read his repair, its fourth attempt after one that no source answered: its
    line comes after the lines of the attempts before it and carries the number 3 (its place
    among the rounds, not its attempt), the repair's commit and his words; with a round 4
    after it, the results still name round 3 beside round 4."""
    silent = replace(attempt(3, None), tip=REPAIRED, at=at(4))
    third = replace(REVIEWED, attempt=4, tip=REPAIRED, counts=Counts(), at=at(5))
    before = reviewed(attempt(1, 2), attempt(2, 1), silent, third)
    landing = landing_of(repaired(before, repair(at(3))))
    said = pr_reviews.lines(landing, "", full=False)
    assert len(said) == 4, said
    assert "no must-fix" in said[3], said
    named = [line for line in said if SHORT in line and WHAT in line]
    assert named == [said[3]], said
    assert re.findall(r"\d+", said[3].split(SHORT)[0]) == ["3"], said
    assert pr_results.review_line(landing, "") == said[3]
    fourth = replace(REVIEWED, attempt=5, tip="5" * 40, counts=Counts(), at=at(6))
    later = replace(landing, reviews=(*landing.reviews, fourth))
    results = pr_results.review_line(later, "")
    assert SHORT in results, results
    assert WHAT in results, results
