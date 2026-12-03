"""The one rule that says if the owner's approval of a merge stands now
(`model/landing/merge_approval.py`, `stands`), as a table of cases over records: what he
approved, what is true now, and whether it stands, for a reader with a look at the repository
and for one with none.

Each case is a record and a look (or none), and the answer: it stands, or the first words of
why it does not."""

from datetime import timedelta
from pathlib import Path
from typing import TYPE_CHECKING, Literal

import msgspec
import pytest
from msgspec.structs import replace

from lem.app.landing import reconcile
from lem.board.duties import merge_said
from lem.kernel.errors import Refusal
from lem.model.landing import (
    merge_approval,
    merge_approval_given,
    merge_front,
    merge_standing,
    proposal_carry,
    propose,
)
from lem.model.owner import merges, verbs
from lem.model.owner.looks import Look, MergeBasis
from lem.records.approvals import Silent
from lem.records.landing.merge import Refused
from lem.records.landing.propose import ReasonKey, Standing
from lem.records.landing.review import Counts, Named
from lem.store import tasks
from unit.landing import filed_story
from unit.landing.merges import BY_OWNER, alone, facing, opened
from unit.landing.proposals import QUIET, approval, full, picked, with_landing
from unit.landing.test_approval_acts import BASE_MOVED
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
# A lowered bar the review found and did not hold.
NOQA = Named(
    name="calc.py",
    line=1,
    what="a comment that tells the linter to skip an unused import",
    holds=False,
    why="the import is used nowhere",
)


def approved(record: Record, careful: tuple[str, ...] = ()) -> Record:
    """`record` open at its pull request, proposed with the look of now, and the owner's
    approval of that proposal."""
    found = with_landing(record, phase="open", pushed=TIP, pull=PULL)
    made = propose.made(found, NOW, careful)
    granted = merge_approval.granted(made, "board", MOMENT, review_seen=None)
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


def lowered(*bars: Named) -> Record:
    """His approval of a proposal whose review found `bars` and holds none of them."""
    return approved(with_landing(opened(), reviews=(replace(REVIEWED, lowered=bars),)))


def lowered_now(record: Record, *bars: Named) -> Record:
    """`record` whose review lists `bars` now."""
    landing = record.landing
    assert landing is not None and landing.reviews
    return with_landing(record, reviews=(replace(landing.reviews[-1], lowered=bars),))


# The bar of pull request 119, and the same file with one more assertion removed.
FEWER = replace(
    NOQA,
    name="tests/unit/guides/test_guides.py",
    what="an assertion of the guide's size is removed",
    why="the guide still names 800 as its limit",
)
MORE = replace(FEWER, what="two assertions of the guide's size are removed")


MERCHANT = Silent(name="merchant", why="no answer")
OWNER_SEAT = Silent(name="owner", why="seat unavailable")


def unread_by(*sources: Silent) -> Record:
    """A request whose personas' read was started twice and nobody answered, the last time
    with `sources` silent."""
    found = full()
    latest = replace(QUIET, silent=sources)
    criteria = replace(found.task.criteria, reads=(QUIET, latest, latest))
    return task_with(found, criteria=criteria)


def unread_now(record: Record, *sources: Silent) -> Record:
    """`record` with the newest silent read's sources now `sources`."""
    criteria = record.task.criteria
    latest = replace(criteria.reads[-1], silent=sources)
    return task_with(
        record, criteria=replace(criteria, reads=(*criteria.reads, latest))
    )


def mixed(record: Record) -> Record:
    """`record` whose approval's first key is of the first form (no facts) and the others
    hold their facts: one key of the first form makes the digest the rule."""
    landing = record.landing
    assert landing is not None and landing.standing is not None
    keys = landing.standing.reason_keys or ()
    assert keys
    first = (replace(keys[0], facts=None), *keys[1:])
    return with_landing(record, standing=replace(landing.standing, reason_keys=first))


def of_the_first_form(record: Record) -> Record:
    """`record` with the keys of its proposal and of his approval in their first form, with
    no facts, as Lem 0.4.10 to 0.4.12 write them."""
    landing = record.landing
    assert landing is not None and landing.proposed is not None
    assert landing.standing is not None

    def bare(keys: tuple[ReasonKey, ...] | None) -> tuple[ReasonKey, ...]:
        return tuple(replace(key, facts=None) for key in keys or ())

    proposed = replace(landing.proposed, reason_keys=bare(landing.proposed.reason_keys))
    standing = replace(landing.standing, reason_keys=bare(landing.standing.reason_keys))
    return with_landing(record, proposed=proposed, standing=standing)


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
    held = merge_approval.granted(
        replace(proposed, reason_keys=None), "board", MOMENT, review_seen=None
    )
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
    return recheck(runs[state])


EARLIER = MOMENT - timedelta(minutes=3)


def saw(record: Record) -> Record:
    """`record` open at its pull request, proposed, and his approval of it given through the
    one writer, which reads the task's word that he reviews it as it is now."""
    found = with_landing(record, phase="open", pushed=TIP, pull=PULL)
    made = propose.made(found, NOW, ())
    seen = found.task.owner_review
    granted = merge_approval.granted(made, "board", MOMENT, review_seen=seen)
    return with_landing(found, proposed=made, standing=granted)


def of_lem_0_4_14(record: Record) -> Record:
    """`record` with its approval as Lem 0.4.14 wrote it: no key of the word it saw."""
    landing = record.landing
    assert landing is not None and landing.standing is not None
    written = msgspec.json.decode(msgspec.json.encode(landing.standing))
    written.pop("review_seen", None)
    old = msgspec.json.decode(msgspec.json.encode(written), type=Standing)
    return with_landing(record, standing=old)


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
        "a reason it is not green is not one the owner approved (decision: 2)",
    ),
    "a replaced reason": (
        lambda: task_with(decided(), decisions=(WHICH,)),
        NOW,
        "a reason it is not green is not one the owner approved (decision: 2)",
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
        "a reason it is not green is not one the owner approved (must-fix: ",
    ),
    "a later review left none": (must_fix_fixed, None, None),
    "the same lowered bar twice, as he approved it": (
        lambda: lowered(NOQA, NOQA),
        None,
        None,
    ),
    "one more lowered bar alike after his approval": (
        lambda: lowered_now(lowered(NOQA, NOQA), NOQA, NOQA, NOQA),
        None,
        "a reason it is not green is not one the owner approved (lowered: calc.py)",
    ),
    "pull request 119: one more assertion removed in the same file": (
        lambda: lowered_now(lowered(FEWER), MORE),
        None,
        "a reason it is not green is not one the owner approved (lowered: tests/",
    ),
    "fewer silent sources of the personas' read than he approved": (
        lambda: unread_now(approved(unread_by(MERCHANT, OWNER_SEAT)), MERCHANT),
        None,
        None,
    ),
    "a new silent source of the personas' read": (
        lambda: unread_now(approved(unread_by(MERCHANT)), MERCHANT, OWNER_SEAT),
        None,
        "a reason it is not green is not one the owner approved (unread: owner)",
    ),
    "a mixed tuple: one key of the first form, the others with facts, as he saw it": (
        lambda: mixed(decided()),
        None,
        None,
    ),
    "a mixed tuple, a reason reworded": (
        lambda: task_with(
            mixed(decided()), decisions=(replace(WHERE, what="Where the words go"),)
        ),
        None,
        "the reasons it is not green or the criteria changed",
    ),
    "an approval with keys of the first form, as he saw it": (
        lambda: of_the_first_form(decided()),
        None,
        None,
    ),
    "an approval with keys of the first form, a reason reworded": (
        lambda: task_with(
            of_the_first_form(decided()),
            decisions=(replace(WHERE, what="Where the words go"),),
        ),
        None,
        "the reasons it is not green or the criteria changed",
    ),
    "the careful line of the fast track, which only the proposal reads": (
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
        "a reason it is not green is not one the owner approved (not-passed)",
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
    "he said after his approval that he reviews this one": (
        lambda: task_with(approved(alone()), owner_review=LATER),
        NOW,
        "the owner said after his approval that he reviews this one",
    ),
    "he said it in the second of his approval, which did not see it": (
        lambda: task_with(approved(alone()), owner_review=MOMENT),
        None,
        "the owner said after his approval that he reviews this one",
    ),
    "his approval saw his word that he reviews this one": (
        lambda: saw(task_with(alone(), owner_review=EARLIER)),
        None,
        None,
    ),
    "his approval saw his word, and he said it again after": (
        lambda: task_with(
            saw(task_with(alone(), owner_review=EARLIER)), owner_review=LATER
        ),
        None,
        "the owner said after his approval that he reviews this one",
    ),
    "an approval of Lem 0.4.14, with no key of the word it saw, and his word": (
        lambda: task_with(
            of_lem_0_4_14(saw(task_with(alone(), owner_review=EARLIER))),
            owner_review=EARLIER,
        ),
        None,
        "the owner said after his approval that he reviews this one",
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
    assert merge_approval_given.given(landing) == landing.standing is not None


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
    # the review that left it, the one on record
    assert REVIEWED.tip == TIP
    assert merge_approval.stands(record).standing == standing


# ---- the cases of pull requests 118, 123 and 125, with an approval that holds the keys ----


@pytest.mark.parametrize("moves", [1, 2])
def test_pull_request_118_his_approval_moves_over_a_clean_rebase_of_filed_items(
    tmp_path: Path, moves: int
) -> None:
    found = filed_story.told(tmp_path, moves, keys=True)
    assert found.proposed.owner_merge is not None
    assert found.proposed.owner_merge.state == "stands"
    after = proposal_carry.approval(found.record, found.world, found.proposed)
    assert after is not None and after.tip == found.proposed.tip
    assert after.reason_keys == ()


def test_pull_request_118_a_commit_by_hand_after_his_approval_ends_it(
    tmp_path: Path,
) -> None:
    found = filed_story.told(tmp_path, 1, hand=True, keys=True)
    assert found.proposed.owner_merge is not None
    assert found.proposed.owner_merge.state == "ended"
    assert proposal_carry.approval(found.record, found.world, found.proposed) is None


def test_pull_request_125_his_newer_word_after_a_proposal_that_ended_the_older_holds_it() -> (
    None
):
    found = approved(alone())
    landing = found.landing
    assert landing is not None and landing.proposed is not None
    ended = replace(landing.proposed, owner_merge=merge_approval.ended("it changed"))
    before = with_landing(found, proposed=ended, standing=None)
    held = merge_standing.kept(before, BASE_MOVED, BY_OWNER, ended.at)
    assert held is not None
    after = reconcile.stood(before, held=held)
    answer = merge_approval.stands(after)
    assert answer.why is None
    assert merge_front.front((after,)) == after.task.slug


def test_the_owners_row_and_the_line_after_a_server_merge_give_the_why_of_now(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    record = task_with(decided(), decisions=(WHERE, WHICH))
    why = merge_approval.stands(record).why
    assert why is not None
    row = merges.merge_row(Look(record=record, basis=MergeBasis()))
    assert row.approval == why
    said = verbs.verb(row, record.task, record.landing)
    assert said == f"The owner's approval does not stand: {why}"
    monkeypatch.setattr(tasks, "read", lambda _state, _slug: record)
    refusal = Refusal("tip", "it was refused", "the owner merges it")
    line = merge_said.refused(Path("state"), record.task.slug, refusal)
    assert line.endswith(f"The owner's approval does not stand: {why}")
    # with no approval on record, the row says nothing of one
    plain = merges.merge_row(Look(record=opened(), basis=MergeBasis()))
    assert plain.approval is None
