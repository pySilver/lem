"""Criterion 11: the added review and landing keys keep the previous records readable."""

import msgspec

from lem.records.base import Frozen, Moment, Sha
from lem.records.landing.record import Landing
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
