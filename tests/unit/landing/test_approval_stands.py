"""The one rule that says if the owner's approval of a merge stands now
(`model/landing/merge_approval.py`, `stands`), as a table of cases over records: what he
approved, what is true now, and whether it stands, for a reader with a look at the repository
and for one with none.

Each case is a record and a look (or none), and the answer: it stands, or the first words of
why it does not."""

from datetime import timedelta
from typing import TYPE_CHECKING, Literal

import pytest
from msgspec.structs import replace

from lem.model.landing import merge_approval, propose
from lem.records.landing.checks import Lowered
from lem.records.landing.merge import Refused
from lem.records.landing.propose import Standing
from lem.records.landing.review import Counts
from unit.landing.merges import alone, facing, opened
from unit.landing.proposals import approval, full, picked, with_landing
from unit.landing.test_approval_keys import LEFT, must_fix_case, recheck
from unit.landing.worlds import (
    CHECKED,
    MOMENT,
    OTHER,
    PULL,
    REVIEWED,
    TIP,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.model.landing.world import World
    from lem.records.record import Record

LATER = MOMENT + timedelta(minutes=3)
NOW = facing()
WHERE = picked(1, "Where the word goes", "the first line")
WHICH = picked(2, "Which word", "the short one")
NOQA = Lowered(path="calc.py", how="noqa", line="import os  # noqa: F401")


def approved(record: Record, careful: tuple[str, ...] = ()) -> Record:
    """`record` open at its pull request, proposed with the look of now, and the owner's
    approval of that proposal."""
    found = with_landing(record, phase="open", pushed=TIP, pull=PULL)
    made = propose.made(found, NOW, careful)
    granted = merge_approval.granted(made, "board", MOMENT)
    return with_landing(found, proposed=made, standing=granted)


def task_with(record: Record, **fields: object) -> Record:
    """The record with the task's `fields` over it."""
    return replace(record, task=replace(record.task, **fields))


def decided() -> Record:
    """His approval of a request that is not green for one decision taken without him."""
    return approved(full(decisions=(WHERE,)))


def criteria_changed() -> Record:
    """His approval, then a new approval of his of criteria worded otherwise: no reason it is
    not green changes, the criteria do."""
    found = decided()
    criteria = found.task.criteria
    first = criteria.approvals[0]
    other = replace(criteria.criteria[0], text="The file holds the word z.")
    again = approval(number=2, at=LATER)
    again = replace(again, criteria=(other, *first.criteria[1:]))
    return task_with(
        found, criteria=replace(criteria, approvals=(*criteria.approvals, again))
    )


def later_must_fix() -> Record:
    """The approval of pull request 123's case, then a later review that left a must-fix."""
    found, _ = must_fix_case()
    later = replace(LEFT, attempt=2, at=LATER)
    return with_landing(found, reviews=(LEFT, later))


def must_fix_fixed() -> Record:
    """The approval of pull request 123's case, then a later review that left none."""
    found, _ = must_fix_case()
    later = replace(LEFT, attempt=2, at=LATER, counts=Counts())
    return with_landing(found, reviews=(LEFT, later))


def unproven() -> Record:
    """His approval of a proposal whose run lowered two bars the record names alike."""
    checked = replace(CHECKED, lowered=(NOQA, NOQA))
    return approved(with_landing(opened(), checked=checked))


def refused(
    source: Literal["github", "lem"], kind: Literal["rule", "tip", "base"]
) -> Record:
    """His approval, and a refusal of the proposed tip on record."""
    found = approved(alone())
    kept = Refused(
        tip=TIP, source=source, kind=kind, line="it was refused", by="owner", at=LATER
    )
    return with_landing(found, refused=kept)


def another_tip() -> Record:
    """His approval of a tip that no proposal judged."""
    found = approved(alone())
    landing = found.landing
    assert landing is not None and landing.standing is not None
    return with_landing(found, standing=replace(landing.standing, tip=OTHER))


def keyless(record: Record) -> Record:
    """His approval of the proposal on record as Lem 0.4.9 granted it: no keys."""
    landing = record.landing
    assert landing is not None and landing.proposed is not None
    proposed = landing.proposed
    held = merge_approval.granted(replace(proposed, reason_keys=None), "board", MOMENT)
    assert held.reason_keys is None
    return with_landing(record, standing=held)


def keyless_reworded() -> Record:
    """An approval with no keys, then the decision behind its reason reworded."""
    found = keyless(decided())
    return task_with(found, decisions=(replace(WHERE, what="Where the words go"),))


def recheck_in(state: str) -> Record:
    """`task-a` approved and in its run of the checks on the moved base, in `state`."""
    runs = {
        "running": None,
        "passed": replace(CHECKED, base="a" * 40),
        "stopped": replace(CHECKED, base="a" * 40, outcome="stopped"),
        "red": replace(CHECKED, base="a" * 40, outcome="red"),
    }
    found = recheck(runs[state])
    landing = found.landing
    assert landing is not None and landing.proposed is not None
    made = propose.made(with_landing(found, phase="open", checked=CHECKED), NOW, ())
    return with_landing(
        found,
        proposed=made,
        standing=merge_approval.granted(made, "board", MOMENT),
    )


# Each case: the record, the look of the reader (None: no look at the repository), and the
# answer: None when his approval stands, else the first words of why it does not.
CASES: dict[str, tuple[Callable[[], Record], World | None, str | None]] = {
    "no approval": (opened, None, "no approval of the owner's"),
    "the proposal he approved, read with no look": (
        lambda: approved(alone()),
        None,
        None,
    ),
    "the proposal he approved, read with the look of now": (
        lambda: approved(alone()),
        NOW,
        None,
    ),
    "a reworded reason": (
        lambda: task_with(
            decided(), decisions=(replace(WHERE, what="Where the words go"),)
        ),
        None,
        None,
    ),
    "a reason that went away": (
        lambda: task_with(decided(), decisions=()),
        None,
        None,
    ),
    "a new reason": (
        lambda: task_with(decided(), decisions=(WHERE, WHICH)),
        None,
        "a reason it is not green is new since the owner's approval (decision: 2)",
    ),
    "a replaced reason": (
        lambda: task_with(decided(), decisions=(WHICH,)),
        NOW,
        "a reason it is not green is new since the owner's approval (decision: 2)",
    ),
    "the criteria changed, the reasons did not": (
        criteria_changed,
        None,
        "the criteria changed since the owner approved the merge",
    ),
    "pull request 123, read with no look": (
        lambda: must_fix_case()[0],
        None,
        None,
    ),
    "pull request 123, read with the look of now": (
        lambda: must_fix_case()[0],
        facing(tip=OTHER),
        None,
    ),
    "a later review left a must-fix": (
        later_must_fix,
        None,
        "a reason it is not green is new since the owner's approval (must-fix: ",
    ),
    "a later review left none": (must_fix_fixed, None, None),
    "a reason the record cannot prove": (
        unproven,
        None,
        "the record cannot prove that a reason it is not green (lowered: calc.py",
    ),
    "the careful line of the fast track, from the proposal": (
        lambda: approved(opened(), careful=("the login",)),
        None,
        None,
    ),
    "GitHub refused the proposed tip": (
        lambda: refused("github", "rule"),
        None,
        f"the merge of {TIP} was refused: it was refused",
    ),
    "the merge's own check refused the proposed tip": (
        lambda: refused("lem", "tip"),
        NOW,
        f"the merge of {TIP} was refused: it was refused",
    ),
    "Lem refused it for a moved base": (lambda: refused("lem", "base"), None, None),
    "an approval of a tip no proposal judged": (
        another_tip,
        None,
        "the change is not the one the owner approved",
    ),
    "its recheck on a moved base runs": (lambda: recheck_in("running"), None, None),
    "its recheck passed": (lambda: recheck_in("passed"), None, None),
    "its recheck stopped": (lambda: recheck_in("stopped"), None, None),
    "its recheck is red": (
        lambda: recheck_in("red"),
        None,
        "a reason it is not green is new since the owner's approval (not-passed)",
    ),
    "an approval with no keys, as he saw it": (
        lambda: keyless(decided()),
        None,
        None,
    ),
    "an approval with no keys, a reason reworded": (
        keyless_reworded,
        None,
        "the reasons it is not green or the criteria changed",
    ),
}


@pytest.mark.parametrize("case", CASES)
def test_his_approval_stands_by_one_rule(case: str) -> None:
    made, look, why = CASES[case]
    record = made()
    answer = merge_approval.stands(record, look)
    landing = record.landing
    on_record = landing.standing if landing else None
    assert answer.approval == on_record
    if why is None:
        assert answer.why is None
        assert answer.standing == on_record is not None
        return
    assert answer.standing is None
    assert (answer.why or "").startswith(why), answer.why


def test_the_approval_on_record_is_given_whether_or_not_it_stands() -> None:
    record = task_with(decided(), decisions=(WHERE, WHICH))
    landing = record.landing
    assert landing is not None
    assert merge_approval.stands(record).standing is None
    assert merge_approval.given(landing) == landing.standing is not None


def test_a_new_reason_holds_the_approval_only_while_it_is_there() -> None:
    first = decided()
    held = task_with(first, decisions=(WHERE, WHICH))
    gone = task_with(held, decisions=(WHERE,))
    assert merge_approval.stands(held).standing is None
    assert merge_approval.stands(gone).standing == merge_approval.stands(first).standing
    assert merge_approval.stands(gone).standing is not None


def test_a_review_of_the_same_tip_before_the_approval_is_the_same_must_fix() -> None:
    record, standing = must_fix_case()
    assert isinstance(standing, Standing)
    keys = standing.reason_keys or ()
    must = [key for key in keys if key.kind == "must-fix"]
    assert len(must) == 1
    assert not must[0].unproven
    # the review that left it, the one on record
    assert REVIEWED.tip == TIP
    assert merge_approval.stands(record).standing == standing
