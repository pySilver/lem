"""The keys of the reasons a proposal is not green (`model/landing/green_reason.py`), written
beside the digest of the reasons on the proposal and on the owner's standing approval, before
any reader takes them. Each case says what the code does today. A case whose name says "today"
pins two readers that disagree, so that the change that makes them agree changes it on purpose.
"""

from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from lem.app.landing import reconcile
from lem.model.landing import (
    green,
    green_checks,
    green_review,
    merge_approval,
    merge_approval_given,
    merge_asked,
    merge_front,
    merge_standing,
    merge_texts,
    propose,
)
from lem.model.landing.merge_asked import Asked
from lem.records.journal.landing import CheckEnd
from lem.records.landing.checks import Lowered
from lem.records.landing.propose import OwnerMerge, Proposed, ReasonKey, Standing
from lem.records.landing.review import Counts
from unit.landing.merges import BY_OWNER, MOVED, SUBJECT, alone, facing, opened
from unit.landing.proposals import full, picked, with_landing
from unit.landing.releases import ProposedOf048, StandingOf048
from unit.landing.test_approval_acts import (
    BASE_MOVED,
    ended_over_an_unshown_rebase,
    proposed_on,
)
from unit.landing.test_carry import RESOLUTION, RESOLUTION_READ
from unit.landing.worlds import (
    BASE,
    BASED,
    CHECKED,
    MOMENT,
    OTHER,
    PROPOSED,
    REVIEWED,
    TIP,
    world,
)

if TYPE_CHECKING:
    from lem.records.landing.checks import Checked
    from lem.records.record import Record

LATER = MOMENT + timedelta(minutes=3)
# The server carrying out his standing approval.
SERVER = Asked(by="owner", via="server", standing=True, subject=SUBJECT)
ENDED = OwnerMerge(
    state="ended", why="the previous approval does not cover the change on the new base"
)
# A reason as Lem 0.4.8 wrote it into a proposal.
OLD_REASON = "nobody approved the criteria"


def test_a_proposal_and_an_approval_of_lem_0_4_8_read_with_no_keys() -> None:
    written = msgspec.json.encode(
        {
            "tip": TIP,
            "base": BASE,
            "green": False,
            "reasons": [OLD_REASON],
            "who_acts": "owner",
            "at": "2026-11-25T10:00:00Z",
        }
    )
    old = msgspec.json.decode(written, type=Proposed)
    assert old.reason_keys is None
    stands = merge_approval.granted(old, "board", MOMENT)
    assert stands.reason_keys is None
    # an approval of a proposal with no keys is written as Lem 0.4.8 wrote it
    raw = msgspec.json.encode(stands)
    assert b"reason_keys" not in raw
    kept = msgspec.json.decode(raw, type=StandingOf048)
    assert msgspec.json.encode(kept) == raw
    standing = msgspec.json.decode(
        msgspec.json.encode(
            {"tip": TIP, "reasons_digest": "d", "by_act": "board", "at": MOMENT}
        ),
        type=Standing,
    )
    assert standing.reason_keys is None


def held_by_0_4_8(
    new: Proposed | Standing | ReasonKey, old_form: type[msgspec.Struct]
) -> None:
    """`new`, as this code writes it, decodes with the struct of Lem 0.4.8, and holds each
    key of that struct with its value."""
    raw = msgspec.json.encode(new)
    old = msgspec.json.decode(raw, type=old_form)
    written = msgspec.json.decode(raw)
    for key, value in msgspec.json.decode(msgspec.json.encode(old)).items():
        assert written[key] == value, key
    for field in msgspec.structs.fields(old_form):
        assert getattr(old, field.name) == getattr(new, field.name), field.name


def test_a_proposal_and_an_approval_this_code_writes_hold_each_old_key_for_lem_0_4_8() -> (
    None
):
    record = alone()
    made = propose.made(record, world(), ())
    assert made.reason_keys is not None
    assert len(made.reason_keys) == len(made.reasons) == 1
    assert made.reason_keys[0].kind == "approved-alone"
    stands = merge_approval.granted(made, "board", MOMENT)
    assert stands.reason_keys == made.reason_keys
    held_by_0_4_8(made, ProposedOf048)
    held_by_0_4_8(stands, StandingOf048)


# The review of the tip before, which left one must-fix: the case of pull request 123.
LEFT = replace(REVIEWED, findings=(), counts=Counts(must_fix=1), to_file=())


def must_fix_case() -> tuple[Record, Standing]:
    """An open request at `OTHER`, which its review of `TIP` does not cover and which left one
    must-fix, proposed with the world now, and the owner's approval of that proposal."""
    now = facing(tip=OTHER)
    record = opened(reviews=(LEFT,))
    made = propose.made(record, now, ())
    stands = merge_approval.granted(made, "board", MOMENT)
    return with_landing(record, proposed=made, standing=stands), stands


def test_the_board_and_the_merge_step_agree_that_an_uncovered_approval_stands() -> None:
    record, stands = must_fix_case()
    now = facing(tip=OTHER)
    landing = record.landing
    assert landing is not None and landing.proposed is not None
    proposed = landing.proposed
    must = ("must-fix", green_review.identity(LEFT), False)
    assert named(proposed.reason_keys or ()) == [
        must,
        ("uncovered", "stale", False),
        ("uncovered", "floor", False),
    ]
    assert proposed.reasons[0].startswith("the review does not cover this change")
    # with no world the words are the must-fix alone, so the digest of the words of 0.4.9
    # differs; the one rule takes the coverage from the proposal, and the line keeps him
    assert green.reasons(record, ()) == ("the review left 1 must-fix",)
    assert merge_approval.stands(record).standing == stands
    assert merge_front.waits(record)
    assert merge_front.front((record,)) == record.task.slug
    # with the world, the merge step's check of his standing merge keeps it too
    assert merge_approval.stands(record, now).standing == stands
    assert merge_asked.tip_why(record, SERVER, now) is None
    # the keys of the read with no world say that it cannot know the coverage
    alone_found = named(tuple(reason.key for reason in green.found(record, ())))
    assert alone_found == [must, ("uncovered", None, True)]


def named(keys: tuple[ReasonKey, ...]) -> list[tuple[str, str | None, bool]]:
    """Each key's kind, subject and whether it is unproven, with no facts."""
    return [(key.kind, key.subject, key.unproven) for key in keys]


def test_his_word_after_a_proposal_that_ended_his_approval_in_the_same_second_stands() -> (
    None
):
    record = alone()
    landing = record.landing
    assert landing is not None and landing.proposed is not None
    ended = replace(landing.proposed, owner_merge=ENDED)
    before = with_landing(record, proposed=ended)
    held = merge_standing.kept(before, BASE_MOVED, BY_OWNER, ended.at)
    assert held is not None
    after = reconcile.stood(before, held=held)
    standing = (after.landing or landing).standing
    assert standing is not None and standing.at == ended.at
    # the order of the writes says his word came last; no moment is compared
    assert merge_approval.stands(after).standing == standing
    assert merge_front.front((after,)) == after.task.slug


def test_a_proposal_that_ends_his_approval_in_the_same_second_ends_it() -> None:
    found = ended_over_an_unshown_rebase()
    landing = found.landing
    assert landing is not None and landing.proposed is not None
    # the approval it ended was given at the moment of the proposal
    assert landing.proposed.at == MOMENT
    assert landing.standing is None
    assert merge_approval.stands(found).standing is None


def recheck(checked: Checked | None, *, keys: bool = True) -> Record:
    """`task-a` approved and in its run of the checks on the moved base, with `checked`: his
    approval of a proposal made with the keys of its reasons, or with `keys` False, of one of
    Lem 0.4.9, with none."""
    found = opened(phase="preparing", based=replace(BASED, base=MOVED), checked=checked)
    found = replace(found, task=replace(found.task, slug="task-a", status="landing"))
    landing = found.landing
    assert landing is not None and landing.proposed is not None
    proposed = landing.proposed
    if keys:
        proposed = propose.made(opened(), world(), ())
    return with_landing(
        found,
        proposed=proposed,
        standing=merge_approval.granted(proposed, "board", MOMENT),
    )


# Each state of the run on the moved base: whether his approval stands by the one rule, and
# whether the task holds the front of the merge line. A run that runs or passed keeps both; a
# stopped one keeps the approval and its place by its moment, and gives the front to the next
# until a run begins again; a red one cannot merge: the approval does not stand while the run
# is red, the task leaves the line, and its builder's fix brings it back.
RECHECKS = {
    "running": (None, True, True),
    "passed": (replace(CHECKED, base=MOVED), True, True),
    "stopped": (replace(CHECKED, base=MOVED, outcome="stopped"), True, False),
    "red": (replace(CHECKED, base=MOVED, outcome="red"), False, False),
}


@pytest.mark.parametrize("state", RECHECKS)
def test_a_stopped_recheck_keeps_the_approval_and_a_red_one_holds_it(
    state: str,
) -> None:
    checked, stands, holds = RECHECKS[state]
    record = recheck(checked)
    if checked is not None:
        # the run's end on the journal, which says when the run stopped
        end = CheckEnd(at=LATER, outcome=checked.outcome, say="the checks ended")
        record = replace(record, journal=(*record.journal, end))
    landing = record.landing
    assert landing is not None
    # the approval on record, which the repair of a red run and the strict base read
    assert merge_approval_given.given(landing) is not None
    assert (merge_approval.stands(record).standing is not None) == stands
    assert merge_front.waits(record) == stands
    assert (merge_front.front((record,)) == "task-a") == holds
    # an approval of Lem 0.4.9 stays on its rule: the digest of the reasons of now, which a
    # run that stopped or went red changes
    old = replace(recheck(checked, keys=False), journal=record.journal)
    held = merge_approval.stands(old).standing is not None
    assert held == (state in {"running", "passed"})


def test_a_carry_through_a_reviewed_resolution_keeps_the_keys_he_approved() -> None:
    # his approval of the proposal before the conflict, which a builder then resolved and a
    # review read clean
    first = propose.made(alone(), world(), ())
    resolved = alone(resolution=RESOLUTION, reviews=(REVIEWED, RESOLUTION_READ))
    approved = merge_approval.granted(first, "board", MOMENT)
    found = proposed_on(with_landing(resolved, proposed=first, standing=approved))
    landing = found.landing
    assert landing is not None and landing.proposed is not None
    assert landing.proposed.owner_merge is not None
    assert landing.proposed.owner_merge.state == "stands"
    assert landing.standing is not None
    assert landing.standing.tip == landing.proposed.tip != first.tip
    assert landing.standing.reason_keys == first.reason_keys
    assert landing.standing.reasons_digest == approved.reasons_digest


def keyed(record: Record) -> tuple[tuple[ReasonKey, ...], str]:
    """The keys of the reasons the record is not green, as a proposal reads them with the
    look of now, and the digest of their words."""
    found = green.found(record, (), world())
    digest = merge_texts.digest_of(
        green.reasons(record, (), world()), PROPOSED.contract
    )
    return tuple(reason.key for reason in found), digest


WHERE = picked(1, "Where the word goes", "the first line")
WHICH = picked(2, "Which word", "the short one")
# The bar the change lowered, with the review's word on it and with none: the words of
# pull request 119.
LOWERED = Lowered(
    path="tests/unit/guides/test_guides.py",
    how="1 assertion(s) fewer",
    reason="the case is removed on the owner's word.",
    reviewer="the reason holds: the owner's word says the 800 is no hard limit",
)
CHANGES = {
    "a new reason": (full(decisions=(WHERE,)), full(decisions=(WHERE, WHICH)), False),
    "a replaced reason": (full(decisions=(WHERE,)), full(decisions=(WHICH,)), False),
    "a reworded decision": (
        full(decisions=(WHERE,)),
        full(decisions=(replace(WHERE, what="Where the words go"),)),
        True,
    ),
    "a reworded bar": (
        with_landing(full(), checked=replace(CHECKED, lowered=(LOWERED,))),
        with_landing(
            full(), checked=replace(CHECKED, lowered=(replace(LOWERED, reviewer=None),))
        ),
        True,
    ),
    # pull request 119's bar, and a repair that removed one more assertion in that file
    "a bar lowered further": (
        with_landing(full(), checked=replace(CHECKED, lowered=(LOWERED,))),
        with_landing(
            full(),
            checked=replace(
                CHECKED, lowered=(replace(LOWERED, how="2 assertion(s) fewer"),)
            ),
        ),
        False,
    ),
}


@pytest.mark.parametrize("change", CHANGES)
def test_a_new_or_replaced_reason_changes_the_keys_and_a_reworded_one_does_not(
    change: str,
) -> None:
    before, after, same = CHANGES[change]
    keys, digest = keyed(before)
    now_keys, now_digest = keyed(after)
    assert keys
    assert (now_keys == keys) == same
    # an approval with no keys: the digest of the words ends it for each of them, as in
    # Lem 0.4.9, and the approval goes
    assert now_digest != digest
    approved = Standing(tip=TIP, reasons_digest=digest, by_act="board", at=MOMENT)
    assert before.landing is not None
    landing = replace(before.landing, proposed=PROPOSED, standing=approved)
    made = replace(PROPOSED, tip=OTHER, reasons=green.reasons(after, (), world()))
    judged = merge_approval.judged(landing, made, carried=True)
    assert judged == OwnerMerge(
        state="ended", why="the reasons it is not green changed"
    )
    assert merge_approval.moved(landing, made, carried=True) is None
    # an approval with the keys: a reworded reason stands; a new or a replaced one does not,
    # and the approval moves to the new tip, where it stands again when that reason goes
    keyed_landing = replace(
        landing,
        proposed=replace(PROPOSED, reason_keys=keys),
        standing=replace(approved, reason_keys=keys),
    )
    made = replace(made, reason_keys=now_keys)
    view = merge_approval.judged(keyed_landing, made, carried=True)
    assert view is not None and (view.state == "stands") == same
    after_it = merge_approval.moved(keyed_landing, made, carried=True)
    assert after_it is not None and after_it.tip == OTHER


SILENT_TRY = replace(REVIEWED, answered=())
FOUND = replace(REVIEWED, findings=(), counts=Counts(must_fix=1), to_file=())
# The must-fix of `FOUND` is told by the review that left it.
FOUND_BY = f"{TIP} 1 {MOMENT.isoformat()}"
UNKNOWN = ("uncovered", None, True, False)
# Each state of the review: the record's reviews, the world's tip, and the keys of its
# reasons (kind, subject, unproven, with words) for a reader with the world and for one with
# none.
REVIEWS = {
    "none answered": ((), TIP, [("unreviewed", None, False, True)], None),
    "one silent try": ((SILENT_TRY,), TIP, [("unreviewed", None, False, True)], None),
    "two silent tries": (
        (SILENT_TRY, replace(SILENT_TRY, attempt=2)),
        TIP,
        [("unreviewed", None, False, True)],
        None,
    ),
    "a stale review": ((REVIEWED,), OTHER, [("uncovered", "stale", False, True)], []),
    "a review below the floor": (
        (replace(REVIEWED, kind="read", floor="full"),),
        TIP,
        [("uncovered", "floor", False, True)],
        [],
    ),
    "a review that covers it": ((REVIEWED,), TIP, [], []),
    "a must-fix": (
        (FOUND,),
        TIP,
        [("must-fix", FOUND_BY, False, False), ("uncovered", "floor", False, True)],
        [("must-fix", FOUND_BY, False, True)],
    ),
}


@pytest.mark.parametrize("state", REVIEWS)
def test_each_review_key_is_the_same_with_a_world_and_with_none_or_says_it_is_unknown(
    state: str,
) -> None:
    reviews, tip, with_world, alone_extra = REVIEWS[state]
    record = opened(reviews=reviews)

    def keys_of(*, world_now: bool) -> list[tuple[object, ...]]:
        found = green_review.review(record, facing(tip=tip) if world_now else None)
        return [
            (one.key.kind, one.key.subject, one.key.unproven, one.text is not None)
            for one in found
        ]

    assert keys_of(world_now=True) == with_world
    # with no world: the same keys where the record alone shows the cause, else what the
    # record shows and one key that says the coverage is unknown
    expected = with_world if alone_extra is None else [*alone_extra, UNKNOWN]
    assert keys_of(world_now=False) == expected


def test_a_lowered_bars_key_holds_its_file_and_how_much_lower_it_is() -> None:
    noqa = Lowered(path="calc.py", how="noqa", line="import os  # noqa: F401")
    ignored = replace(noqa, how="type: ignore", line="import os  # type: ignore")
    other = Lowered(path="other.py", how="noqa")
    checked = replace(CHECKED, lowered=(noqa, ignored, other))
    landing = with_landing(opened(), checked=checked).landing
    assert landing is not None
    keys = [one.key for one in green_checks.checks(landing)]
    assert named(tuple(keys)) == [
        ("lowered", "calc.py", False),
        ("lowered", "calc.py", False),
        ("lowered", "other.py", False),
    ]
    # two marks of other kinds in one file hold other facts; the words of each name how
    assert keys[0].facts != keys[1].facts
    # pull request 119: one more assertion removed in the same file is another fact
    fewer = Lowered(path=LOWERED.path, how="1 assertion(s) fewer")
    more = replace(fewer, how="2 assertion(s) fewer")
    [one] = green_checks.checks(
        replace(landing, checked=replace(CHECKED, lowered=(fewer,)))
    )
    [two] = green_checks.checks(
        replace(landing, checked=replace(CHECKED, lowered=(more,)))
    )
    assert (one.key.kind, one.key.subject) == (two.key.kind, two.key.subject)
    assert one.key != two.key


def test_a_later_review_that_leaves_a_must_fix_leaves_another_key() -> None:
    first = green_review.review(opened(reviews=(FOUND,)), None)
    later = replace(FOUND, attempt=2, at=LATER)
    again = green_review.review(opened(reviews=(FOUND, later)), None)
    assert first[0].key.kind == again[0].key.kind == "must-fix"
    assert first[0].key != again[0].key
    assert not first[0].key.unproven


class FirstFormKey(msgspec.Struct, frozen=True, kw_only=True, omit_defaults=True):
    """`ReasonKey` in its first form, as Lem 0.4.10 and 0.4.11 read and write it: no facts."""

    kind: str
    subject: str | None = None
    unproven: bool = False


def test_a_key_with_facts_holds_each_key_of_its_first_form_and_a_key_of_it_reads() -> (
    None
):
    made = propose.made(alone(), world(), ())
    keys = made.reason_keys
    assert keys and all(key.facts is not None for key in keys)
    for key in keys:
        held_by_0_4_8(key, FirstFormKey)
    # a key of the first form reads with no facts, which the rule does not compare
    raw = msgspec.json.encode(FirstFormKey(kind="must-fix"))
    assert msgspec.json.decode(raw, type=ReasonKey).facts is None
