"""The record each act on the owner's standing approval writes, pinned byte for byte as Lem
wrote it at `1abdb17aa`: the grant (his own word refused for the base, for the front of the
merge line, and by GitHub for a head behind its base), the carry of a new proposal (it stands,
or it ends), and the clear of a start over.

Each case encodes the whole record the act gives and pins the sha256 of that JSON. A key that a
later release added beside the old ones (`reason_keys` of the proposal and of the approval) is
taken out before the digest, so the pin says: the same bytes as before, but for the new keys.
"""

import hashlib
from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from lem.app.landing import propose_made, reconcile
from lem.kernel.errors import Refusal
from lem.model.landing import (
    behind_kept,
    front_kept,
    merge_approval,
    merge_front,
    merge_standing,
    merge_texts,
    proposal_carry,
    propose,
)
from lem.model.task import ending
from lem.records.landing.merge import Refused
from lem.records.landing.propose import Standing
from lem.records.landing.record import Landing
from unit.landing.merges import BY_OWNER, INTENT, alone, opened
from unit.landing.test_carry import (
    CARRIED,
    NOW,
    RESOLUTION,
    RESOLUTION_READ,
    UNSHOWN,
)
from unit.landing.worlds import MOMENT, PROPOSED, PULL, REVIEWED, TIP, world

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.records.record import Record

LATER = MOMENT + timedelta(minutes=3)
# The keys that a release after `1abdb17aa` writes beside the old ones.
NEW_KEYS = ("reason_keys",)
# The release of Lem whose code the pins were taken on (`1abdb17aa`).
PINNED_ON = "0.4.8"
BASE_MOVED = Refusal("base", "the base moved", "lem land next task-a")
FRONT = Refusal(merge_front.CODE, "task-b holds the front", "nothing to do")
KEPT = Refused(tip=TIP, source="lem", kind="rule", line="rule", by="merger", at=MOMENT)


def without_new_keys(found: dict[str, object]) -> dict[str, object]:
    """`found`, a landing as JSON, with no key that a later release added."""
    for name in ("proposed", "standing"):
        part = found.get(name)
        if isinstance(part, dict):
            for key in NEW_KEYS:
                part.pop(key, None)
    # a review says that it judged the bar, a key of the release after Lem 0.4.17
    for name in ("reviews", "archived"):
        reviews = found.get(name)
        for review in reviews if isinstance(reviews, list) else ():
            if isinstance(review, dict):
                review.pop("bar_listed", None)
    return found


def pinned(record: Record) -> str:
    """The sha256 of the record's JSON, with no key that a later release added, and with the
    release the pins were taken on: a record's `release` is the app's own, which no act
    writes, and it moves with each release of Lem."""
    found = msgspec.json.decode(msgspec.json.encode(record))
    found["release"] = PINNED_ON
    landing = found.get("landing")
    if isinstance(landing, dict):
        without_new_keys(landing)
    return hashlib.sha256(msgspec.json.encode(found)).hexdigest()


def approved(record: Record) -> Record:
    """`record` with the owner's approval of its proposed tip, by the digest of its proposal."""
    landing = record.landing
    assert landing is not None and landing.proposed is not None
    proposed = landing.proposed
    digest = merge_texts.digest_of(proposed.reasons, proposed.contract)
    standing = Standing(
        tip=proposed.tip, reasons_digest=digest, by_act="board", at=MOMENT
    )
    return replace(record, landing=replace(landing, standing=standing))


def granted_for_the_base() -> Record:
    """His own word, refused because the base moved: the refusal and his approval."""
    record = alone()
    held = merge_standing.kept(record, BASE_MOVED, BY_OWNER, MOMENT)
    assert held is not None
    return reconcile.stood(record, held=held)


def granted_behind_the_front() -> Record:
    """His own word, refused because another task holds the front: his approval, and the
    refusal kept for the tip goes; the intent stays."""
    record = alone(intent=INTENT, refused=KEPT)
    landing = front_kept.kept(record, FRONT, BY_OWNER, LATER)
    assert landing is not None
    return replace(record, landing=landing)


def granted_for_a_head_behind() -> Record:
    """His own word, refused by GitHub for a head behind its base."""
    record = alone(intent=INTENT, refused=KEPT)
    return replace(record, landing=behind_kept.behind(record, BY_OWNER, LATER))


def proposed_on(record: Record) -> Record:
    """The record after `propose` on the tip a clean rebase made (`NOW`)."""
    made = propose.made(record, NOW, ())
    judged, read = proposal_carry.judged(record, NOW, made)
    approval = proposal_carry.approval(record, NOW, made)
    return propose_made.opened(
        record, made=judged, pull=PULL, read=read, approval=approval
    )


def carried_over_a_clean_rebase() -> Record:
    """A new proposal over a rebase git showed: his approval moves to the new tip."""
    found = proposed_on(approved(alone(based=CARRIED)))
    landing = found.landing
    assert landing is not None and landing.proposed is not None
    assert landing.proposed.owner_merge is not None
    assert landing.proposed.owner_merge.state == "stands"
    assert landing.standing is not None
    assert landing.standing.tip == landing.proposed.tip
    return found


def carried_over_a_reviewed_resolution() -> Record:
    """A new proposal over a conflict a builder resolved and a review read clean: his
    approval moves to the new tip (his ruling: it stands through a conflict)."""
    resolved = alone(resolution=RESOLUTION, reviews=(REVIEWED, RESOLUTION_READ))
    found = proposed_on(approved(resolved))
    landing = found.landing
    assert landing is not None and landing.proposed is not None
    assert landing.proposed.owner_merge is not None
    assert landing.proposed.owner_merge.state == "stands"
    return found


def ended_over_an_unshown_rebase() -> Record:
    """A new proposal over a rebase git did not show: his approval ends, with why."""
    found = proposed_on(approved(alone(based=UNSHOWN)))
    landing = found.landing
    assert landing is not None and landing.proposed is not None
    assert landing.proposed.owner_merge is not None
    assert landing.proposed.owner_merge.state == "ended"
    assert landing.standing is None
    return found


def cleared_at_a_start_over() -> Record:
    """The landing starts over: his approval ends, and the proposal says why."""
    return ending.started_over(approved(alone()), "the owner asked for it")


# Each act, and the digest of the record it wrote at `1abdb17aa`.
ACTS: dict[str, tuple[Callable[[], Record], str]] = {
    "grant for the base": (
        granted_for_the_base,
        "892b66d860c7403c1610d898afec73e57622ea75ce120cb314a93e75394a636d",
    ),
    "grant behind the front": (
        granted_behind_the_front,
        "85b663aa62a4f5071b595b3d1b7966a11639a46a44eb8f4016cafb3a8d754d4c",
    ),
    "grant for a head behind": (
        granted_for_a_head_behind,
        "82dd68040dcdf28011564862ea7e3f5dec42a79a30c159eb9369cee70d7b72f3",
    ),
    "carry over a clean rebase": (
        carried_over_a_clean_rebase,
        "46b6c237b488819c21f1832af5b5d4b90af9b7f31c9c68a1ab092dd1e6768d66",
    ),
    "carry over a reviewed resolution": (
        carried_over_a_reviewed_resolution,
        "dc8c5a9b1baa8c67067dcd8842203fa6acf35f46e33cf026303bd34fc78b8414",
    ),
    "end over an unshown rebase": (
        ended_over_an_unshown_rebase,
        "42c3e3db5b56ef5227020053e0ee5145d9184e2f1749d4f7356848e70bf8f404",
    ),
    "clear at a start over": (
        cleared_at_a_start_over,
        "ae4835c24d8fcf102d8d87b2b6631a42fda15d5047a4a1277646e4cd6ff21bb1",
    ),
}


@pytest.mark.parametrize("act", ACTS)
def test_each_act_writes_the_record_it_wrote_before_but_for_the_new_keys(
    act: str,
) -> None:
    made, digest = ACTS[act]
    assert pinned(made()) == digest


# A tip Lem pushed after the proposal of `TIP` that no proposal confirmed, the rebase that
# began there and git did not show (`UNSHOWN`'s tip), and a later tip than the rebase left.
PUSHED = "3" * 40
LATER_TIP = "6" * 40
OVERLAP = replace(UNSHOWN, before=PUSHED)
PUSHED_WHY = (
    f"the rebase started from `{PUSHED[:9]}`, a tip pushed after the proposal of "
    f"`{TIP[:9]}`"
)


def ended_why(landing: Landing) -> str:
    """Why a new proposal at `LATER_TIP` that no carry covers ends his approval."""
    judged = merge_approval.judged(
        landing, replace(PROPOSED, tip=LATER_TIP), carried=False
    )
    assert judged is not None and judged.state == "ended"
    return judged.why


def test_when_the_causes_of_an_ended_carry_overlap_the_pushed_source_is_named_first() -> (
    None
):
    approved = Standing(tip=TIP, reasons_digest="d", by_act="board", at=MOMENT)
    landing = Landing(
        proposed=PROPOSED, standing=approved, pushed=PUSHED, based=OVERLAP
    )
    # the order of `standing.standing` at `1abdb17aa`: the pushed source, then the rebase git
    # did not show, then the tip changed after the rebase, then the approval's cover
    assert ended_why(landing) == PUSHED_WHY
    unpushed = replace(landing, pushed=None)
    assert ended_why(unpushed).startswith(
        "the rebase could not be shown to keep the change"
    )
    shown = replace(unpushed, based=replace(OVERLAP, carried=True, unshown_paths=()))
    assert ended_why(shown) == "the tip changed after the rebase"
    same = replace(
        shown, based=replace(OVERLAP, carried=True, unshown_paths=(), tip=LATER_TIP)
    )
    assert ended_why(same) == (
        "the previous approval does not cover the change on the new base"
    )


def test_a_grant_of_a_green_proposal_writes_no_reason_as_an_empty_list() -> None:
    made = propose.made(opened(), world(), ())
    assert made.green
    assert made.reason_keys == ()
    stands = merge_approval.granted(made, "board", MOMENT, review_seen=None)
    assert stands.reason_keys == ()
    assert msgspec.json.encode(stands).endswith(b',"reason_keys":[]}')
