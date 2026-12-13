"""Carry and coverage over a rebase (`landing.md` D), computed from facts: git's merge onto the
new base against the new tree, of the tip before the rebase when the newest review covers it (the
tip it read, an earlier carry, or the items `file` committed after either), else of the reviewed
tip; never from a record of the rebase.

A review carries over a rebase only where that merge is clean and is the new tip's tree, the
same tree id, so the same content and modes; matching patch ids are not enough. A must-fix the
review left stays open through any carry. A merge read carries over a clean rebase with its real
verdict, and over a conflict only where one read of the resolution found nothing.

The owner's approval of the tip proposed before carries by one more proof, its own and no
review's: git's merge of that tip onto origin's base as it is now is clean and is the tree of the
tip now, which holds that base (`onto`, which only `propose` asks git, in
`app/landing/propose_onto.py`). It judges one clean rebase and many alike, a builder's
resolution whose tree is that merge too, and never keeps a tip whose tree differs. It counts
only while his approval on record is of the tip proposed before, or the merge agent's newest
read of that tip says merge (`approved_tip`), so that the read that cleared the front of the
merge line carries to the rebased tip with no second read; the read carries by it only while no
approval of his ended at the new proposal (`proposal_carry.judged`).
"""

from typing import TYPE_CHECKING

from lem.model.landing import merge_why, mergeread
from lem.records.landing.propose import MergeRead

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.base import Sha
    from lem.records.landing.propose import Proposed
    from lem.records.landing.record import Landing
    from lem.records.landing.review import Reviewed


def newest(landing: Landing) -> Reviewed | None:
    """The newest review of the change that some reviewer answered."""
    answered = [one for one in landing.reviews if one.answered and one.of == "change"]
    return answered[-1] if answered else None


def source(landing: Landing, target: World | Proposed) -> Sha | None:
    """The tip whose review carried onto the tip now: the newest answered review, which `base`
    judged by git's merge onto this base of its tip, or of the tip before the rebase that it
    covered, when that merge was the tip's tree and no commit came after. Older records
    without the reviewed tip need a review that predates the rebase. None when no review
    carried."""
    review, based = newest(landing), landing.based
    if review is None or based is None or not based.carried:
        return None
    if based.tip != target.tip or based.base != target.base:
        return None
    reviewed = based.reviewed
    if reviewed is None:
        return review.tip if review.at < based.at else None
    return review.tip if reviewed == review.tip else None


# The kinds of the reasons a proposal is not green that say that no review covered its tip.
UNCOVERED = frozenset(("uncovered", "unreviewed"))


def proposal_covered(landing: Landing) -> Reviewed | None:
    """The newest answered review of the change, when the proposal on record judged that it
    covered the proposed tip: it came no later than the proposal, and the proposal keeps the
    keys of its reasons (`Proposed.reason_keys`, None before Lem 0.4.10) with none that says
    the review does not cover the tip. It lasts past a rebase's record, which a conflict's
    resolution replaces with a `Based` that carried nothing, so that a review that a clean
    rebase carried onto the proposed tip still covers the tip a conflict then met; else None."""
    review, proposed = newest(landing), landing.proposed
    if review is None or proposed is None or proposed.reason_keys is None:
        return None
    if review.at > proposed.at:
        return None
    if any(key.kind in UNCOVERED for key in proposed.reason_keys):
        return None
    return review


def covers_before(landing: Landing, before: Sha) -> bool:
    """Whether the newest answered review of the change covers `before`, the tip a conflict
    met: it read that tip, or the proposal of that tip judged that it covered it
    (`proposal_covered`)."""
    review = newest(landing)
    if review is None:
        return False
    if review.tip == before:
        return True
    proposed = landing.proposed
    return (
        proposed is not None
        and proposed.tip == before
        and proposal_covered(landing) is not None
    )


def approved_tip(landing: Landing) -> Sha | None:
    """The tip proposed before, while his approval on record is of it, or while the merge
    agent's newest read of it says merge (`mergeread.latest`): the one tip whose merge onto
    origin's base as it is now can carry his approval or that read (`onto`); else None."""
    proposed, approval = landing.proposed, landing.standing
    if proposed is None:
        return None
    if approval is not None and approval.tip == proposed.tip:
        return proposed.tip
    read = mergeread.latest(landing)
    return proposed.tip if read is not None and read.verdict == "merge" else None


def proposed_carries(landing: Landing, world: World, *, onto: bool = False) -> bool:
    """Whether the tip proposed before is the change now: the same tip on the base its checks
    ran on, or the same tip that `base` put on origin's base as it is now and that holds it,
    so that it merges as that tip; or, while his approval on record is of the tip proposed
    before, the tip now whose tree is git's merge of that tip onto origin's base as it is now
    (`onto`); or the tip whose review a rebase git showed carried onto the tip now
    (`land.tip_carry` on `main`, `same` and `rebase`), or that review's tip with only the items
    Lem filed after it, as git proved (`World.proposal_items_from`), over each clean rebase that
    review carried over."""
    proposed = landing.proposed
    if proposed is None:
        return False
    if proposed.tip == world.tip:
        return proposed.base == world.base or put_on(landing, world)
    if onto and approved_tip(landing) is not None:
        return True
    reviewed = source(landing, world)
    if reviewed is None:
        return False
    based = landing.based
    from_proposal = based is not None and based.before == proposed.tip
    filed = world.proposal_items_from == reviewed
    return reviewed == proposed.tip or from_proposal or filed


def put_on(landing: Landing, world: World) -> bool:
    """Whether `base` put the tip now on origin's base as it is now, and the tip holds it, so
    that the tip merges as itself: a base that moved, or went back under the tip, after the last
    move of `base` is not one it put the tip on. A tip that `base` put on the new base and that
    holds it is the same change as the proposal of that tip on the base its checks ran on."""
    based = landing.based
    return (
        world.base_in_tip
        and based is not None
        and (based.tip, based.base) == (world.tip, world.base)
    )


def latest(landing: Landing) -> MergeRead | None:
    """The merge agent's newest read of the tip proposed before, when it gave a real verdict;
    None after an unusable answer, which an older verdict never stands in for."""
    proposed = landing.proposed
    reads = [read for read in landing.reads if proposed and read.tip == proposed.tip]
    if not reads:
        return None
    last = reads[-1]
    return None if last.verdict is None or last.no_answer else last


def read_carries(
    landing: Landing, world: World, *, onto: bool = False
) -> MergeRead | None:
    """The merge agent's read of the tip proposed before, carried onto the tip a clean rebase
    made, by the proofs of `proposed_carries` (`onto` too, which its caller gives only while
    his approval stands after the new proposal); else None."""
    proposed, read = landing.proposed, latest(landing)
    if proposed is None or read is None or proposed.tip == world.tip:
        return None
    carries = proposed_carries(landing, world, onto=onto)
    return moved(read, world, landing.reads) if carries else None


def moved(read: MergeRead, world: World, reads: tuple[MergeRead, ...]) -> MergeRead:
    """The read `read`, one of the landing's `reads`, carried onto the tip and base now, with
    the gap it names and its review file. The carry has no call on a moved base, so its `why`
    is the reason for its verdict (`merge_why.verdict_why`), never the sentence of the call
    of the read it came from, and `verdict_why` holds the same text, which tells it from a
    carry of Lem 0.4.25. The digest of the criteria that the read kept stays the read's
    (`MergeRead.criteria_digest`)."""
    why = merge_why.verdict_why(read, reads)
    return MergeRead(
        tip=world.tip or read.tip,
        base=world.base,
        base_tree=world.base_tree,
        verdict=read.verdict,
        why=why,
        verdict_why=why,
        by=read.by,
        brief=read.brief,
        dispatch=read.dispatch,
        gap=read.gap,
        review=read.review,
        owner_careful=read.owner_careful,
        criteria_digest=read.criteria_digest,
        carried_from=read.tip,
        at=world.now,
    )
