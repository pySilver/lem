"""Criterion 11: the added review and landing keys keep the previous records readable; and the
list of reasons at the stop, the keys of it that the owner's merge answer keeps and the number of
his words that he reviews the task, which his approval keeps too, keep the records of the release
before the list readable (`docs/plans/2026-12-10-stop-merge-answer-merges-once.md`, task 1)."""

import msgspec
from msgspec.structs import replace

from lem.records.base import Frozen, Moment, Sha
from lem.records.landing.propose import ReasonKey
from lem.records.landing.record import Landing, Listed, StopList
from lem.records.landing.review import Counts, Finding, Reviewed
from unit.landing.worlds import MOMENT, TIP


class ReviewedBefore(Frozen, frozen=True, kw_only=True):
    """The fields of the review fixture as Lem 0.4.27 reads them."""

    attempt: int
    tip: Sha
    of: str
    scope: str
    floor: str
    kind: str
    at: Moment
    answered: tuple[str, ...] = ()
    counts: Counts = Counts()


class LandingBefore(Frozen, frozen=True, kw_only=True):
    """The fields of the landing fixture as Lem 0.4.27 reads them."""

    round: int = 1
    pushed: Sha | None = None
    reviews: tuple[ReviewedBefore, ...] = ()


OLD_REVIEW = ReviewedBefore(
    attempt=1,
    tip=TIP,
    of="change",
    scope="whole",
    floor="round",
    kind="round",
    at=MOMENT,
    answered=("claude",),
    counts=Counts(must_fix=1),
)
MUST = Finding(
    id="m1.1",
    level="must-fix",
    where="checkout.py:total",
    title="the total leaves out the shipping cost",
    what="the customer pays the subtotal even when a shipping cost applies",
    against="over",
)


def test_review_records_keep_the_old_keys_beside_the_finding_list() -> None:
    before = msgspec.json.encode(OLD_REVIEW)
    old = msgspec.json.decode(before, type=dict[str, object])
    read = msgspec.json.decode(before, type=Reviewed)
    assert read.counts == OLD_REVIEW.counts
    assert msgspec.json.decode(msgspec.json.encode(read), type=dict[str, object]) == old

    expected = {**old, "must": [msgspec.to_builtins(MUST)]}
    made = msgspec.json.decode(msgspec.json.encode(expected), type=Reviewed)
    written = msgspec.json.encode(made)
    assert msgspec.json.decode(written, type=dict[str, object]) == expected
    assert msgspec.json.decode(written, type=ReviewedBefore) == OLD_REVIEW


def test_landing_records_keep_the_old_keys_beside_the_merge_answer() -> None:
    legacy = LandingBefore(round=2, pushed=TIP, reviews=(OLD_REVIEW,))
    before = msgspec.json.encode(legacy)
    old = msgspec.json.decode(before, type=dict[str, object])
    read = msgspec.json.decode(before, type=Landing)
    assert read.reviews[0].counts == OLD_REVIEW.counts
    assert msgspec.json.decode(msgspec.json.encode(read), type=dict[str, object]) == old

    answer = {"round": 3, "answer": "merge", "at": MOMENT, "tip": TIP, "contract": "c"}
    expected = msgspec.to_builtins({**old, "answers": [answer]})
    made = msgspec.json.decode(msgspec.json.encode(expected), type=Landing)
    written = msgspec.json.encode(made)
    assert msgspec.json.decode(written, type=dict[str, object]) == expected
    assert msgspec.json.decode(written, type=LandingBefore) == legacy


class AnswerBefore(Frozen, frozen=True, kw_only=True):
    """The fields of a stop answer as the release before the list reads them."""

    round: int
    answer: str
    at: Moment
    tip: Sha | None = None
    contract: str | None = None
    review_seen: Moment | None = None


class StandingBefore(Frozen, frozen=True, kw_only=True):
    """The fields of the owner's standing approval as the release before the count reads
    them."""

    tip: Sha
    reasons_digest: str
    by_act: str
    at: Moment
    reason_keys: tuple[ReasonKey, ...] | None = None
    review_seen: Moment | None = None


class LandingAnswered(Frozen, frozen=True, kw_only=True):
    """The fields of a landing with the owner's answers and approval as the release before
    the list reads them."""

    round: int = 1
    reviews: tuple[ReviewedBefore, ...] = ()
    answers: tuple[AnswerBefore, ...] = ()
    standing: StandingBefore | None = None


KEY = ReasonKey(kind="unapproved", facts="f")
OLD_ANSWER = AnswerBefore(
    round=3, answer="merge", at=MOMENT, tip=TIP, contract="c", review_seen=MOMENT
)
OLD_STANDING = StandingBefore(
    tip=TIP,
    reasons_digest="d",
    by_act="stop-answer",
    at=MOMENT,
    reason_keys=(KEY,),
    review_seen=MOMENT,
)


def test_the_list_the_answer_s_keys_and_the_count_keep_the_old_keys_readable() -> None:
    legacy = LandingAnswered(
        round=2, reviews=(OLD_REVIEW,), answers=(OLD_ANSWER,), standing=OLD_STANDING
    )
    before = msgspec.json.encode(legacy)
    old = msgspec.json.decode(before, type=dict[str, object])
    read = msgspec.json.decode(before, type=Landing)
    assert (read.answers[0].listed, read.answers[0].review_count) == (None, None)
    assert read.standing is not None
    assert read.standing.review_count is None
    assert read.stop_lists == ()
    assert msgspec.json.decode(msgspec.json.encode(read), type=dict[str, object]) == old

    answer = replace(read.answers[0], listed=(KEY,), review_count=1)
    standing = replace(read.standing, review_count=1)
    listed = StopList(round=3, reasons=(Listed(key=KEY, text="nobody"),), at=MOMENT)
    made = replace(read, answers=(answer,), standing=standing, stop_lists=(listed,))
    written = msgspec.json.encode(made)
    new = msgspec.json.decode(written, type=dict[str, object])
    assert set(new) - set(old) == {"stop_lists"}
    assert {key: new[key] for key in old if key not in {"answers", "standing"}} == {
        key: old[key] for key in old if key not in {"answers", "standing"}
    }
    assert msgspec.json.decode(written, type=LandingAnswered) == legacy
