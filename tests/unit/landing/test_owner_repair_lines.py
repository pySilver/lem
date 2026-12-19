"""The round of the owner's repair at the merge in the pull request (criterion 6 of
`docs/plans/2026-12-14-owner-repair-at-the-merge-gets-its-review.md`, task 4): the review part
lists, after the rounds before it, the round that read his repair, with the commit it read, the
quote and the time of his word, none of his note, and what it found ("no must-fix"); the
results of the body name that round too, beside a newer one.

The story is the one of criterion 1: rounds 1 and 2 read the tip he asked to repair, `TIP`, he
answered the merge call with Repair, and round 3 read the builder's commit `REPAIRED` with no
must-fix. A line is checked by the values it must carry (the round's number, the commit, the
quote and the time of his word) and the one it must not (his note), never by its words."""

import re
from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from lem.app.landing import merge_notes, pr_results, pr_reviews
from lem.records.landing.record import Landing
from lem.records.landing.review import Counts
from lem.records.owner_word import OwnerWord
from unit.landing.owner_repairs import (
    NO_COMMIT,
    REPAIRED,
    WHAT,
    repair,
    repaired,
    word,
)
from unit.landing.test_owner_repair_round import at, attempt, landing_of, reviewed
from unit.landing.worlds import REVIEWED

if TYPE_CHECKING:
    from lem.records.base import Moment

SHORT = REPAIRED[:9]
# The merge agent's fix that a bare Repair sent (`docs/plans/2026-12-18-repairs-carry-their-fix.md`,
# criterion 6), and an invented message the owner typed, whose first sentence Lem checked as his
# Repair: the rest of it stays off the pull request.
FIX = "remove the 14 references; change only comments and docstrings"
QUOTE = "Repair."
REST = "The orchard report is for Tuesday."
TYPED = f"{QUOTE} {REST}"


def test_the_round_of_his_repair_names_its_number_commit_and_his_words() -> None:
    """Round 3 read his repair, its fourth attempt after one that no source answered: its
    line comes after the lines of the attempts before it and carries the number 3 (its place
    among the rounds, not its attempt), the repair's commit and his pick's quote and time, and
    no line holds his note; with a round 4 after it, the results still name round 3 beside
    round 4."""
    silent = replace(attempt(3, None), tip=REPAIRED, at=at(4))
    third = replace(REVIEWED, attempt=4, tip=REPAIRED, counts=Counts(), at=at(5))
    before = reviewed(attempt(1, 2), attempt(2, 1), silent, third)
    landing = landing_of(repaired(before, repair(at(3))))
    said = pr_reviews.lines(landing, "", full=False)
    assert len(said) == 4, said
    assert "no must-fix" in said[3], said
    proof = landing.repairs[-1].proof
    quote = f'"{proof.quote}"'
    named = [line for line in said if SHORT in line and quote in line]
    assert named == [said[3]], said
    assert proof.when() in said[3], said
    assert not [line for line in said if WHAT in line], said
    assert re.findall(r"\d+", said[3].split(SHORT)[0]) == ["3"], said
    assert pr_results.review_line(landing, "") == said[3]
    fourth = replace(REVIEWED, attempt=5, tip="5" * 40, counts=Counts(), at=at(6))
    later = replace(landing, reviews=(*landing.reviews, fourth))
    results = pr_results.review_line(later, "")
    assert SHORT in results, results
    assert quote in results, results
    assert WHAT not in results, results
    # 2026-12-18, criterion 6: a Repair that sent the merge agent's fix ends with no commit, a
    # Repair with no fix, and he answers Repair at a review's stop, each with the message he
    # typed: the body the merge edits names each with when he gave it, and the round of a
    # Repair with a fix names that fix; no line holds the rest of his message, which the record
    # keeps for the builder (review 2, item 4)
    sent = {**typed(3, ended=at(4)), "fix": FIX, "note": TYPED}
    raw = msgspec.to_builtins(landing_of(repaired(before, sent, typed(5))))
    assert isinstance(raw, dict)
    stop = {"round": 2, "answer": "repair", "at": at(6), "note": TYPED}
    stop = {**stop, "proof": typed(6)["proof"]}
    answered = {**raw, "answers": [msgspec.to_builtins(stop)]}
    record = replace(
        before, landing=msgspec.json.decode(msgspec.json.encode(answered), type=Landing)
    )
    body = merge_notes.body_of("", record, None) or ""
    (merge,) = [line for line in body.splitlines() if word(at(3)).when() in line]
    assert (FIX in merge, NO_COMMIT in merge) == (True, True), body
    (bare,) = [line for line in body.splitlines() if word(at(5)).when() in line]
    assert QUOTE in bare, body
    assert [line for line in body.splitlines() if word(at(6)).when() in line], body
    assert REST not in body, body
    fixed = landing_of(repaired(before, {**typed(3), "fix": FIX, "note": TYPED}))
    assert FIX in pr_reviews.lines(fixed, "", full=False)[3]
    assert REST not in pr_results.review_line(fixed, ""), fixed


def typed(minute: int, *, ended: Moment | None = None) -> dict[str, object]:
    """His Repair at the merge call at `minute`, by the message `TYPED` he typed in the task's
    session, whose sentence Lem checked is `QUOTE`; its builder ended with no commit at
    `ended`."""
    proof = OwnerWord(source="typed", quote=QUOTE, message=TYPED, at=at(minute))
    made = repair(at(minute), what=TYPED, ended=ended)
    return {**made, "proof": msgspec.to_builtins(proof)}
