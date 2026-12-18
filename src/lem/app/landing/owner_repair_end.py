"""`lem land repair SLUG --none REASON`: the end of the owner's repair at the merge call whose
builder committed nothing (`app/landing/owner_repair.py`).

It is taken beside the due step while his repair of the proposed tip has his words and has not
ended, and that step is its wait (`model/landing/owner_repair.session_step`): a commit of the
builder moves the tip, and the due step is then the new round, so the end with no commit is
refused for it. It ends the repair with the builder's reason, and the span of its builder when
it is still open, in one write: the hold of the tip ends, and its merge is the owner's again,
whatever `branch.land` says now. It takes no proof of his word: his word started the repair,
and the end is the builder's. With no repair at the merge call that runs, and his Repair at the
review's stop due, it ends that one (`stop_repair_end.py`).
"""

from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import merge_step, stop_repair_end
from lem.app.landing.owner_repair import STEP
from lem.kernel.errors import Refusal
from lem.model.landing import owner_repair as rules
from lem.model.landing import repair_offer, review_run
from lem.records.base import Frozen
from lem.records.landing.record import Landing
from lem.records.landing.repair import OwnerRepair, RepairEnded
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.frame import Context
    from lem.kernel.envelope import Envelope
    from lem.model.landing.world import Due


class Ended(Frozen, frozen=True, kw_only=True):
    """His repair as it is on record after its builder ended with no commit."""

    repair: OwnerRepair


def ending(context: Context, due: Due) -> bool:
    """Whether the end of his repair with no commit is taken beside the due step `due`: his
    repair of the proposed tip has his words, and `due` is its wait, which a commit of its
    builder, a moved tip, replaces with a new round."""
    found = rules.running(context.record.landing or Landing())
    taken = found is not None and found.what is not None
    return taken and due == rules.session_step(context.record)


def noned(context: Context, *, why: str) -> Ended:
    """End his repair of the proposed tip with no commit, for the builder's reason `why`,
    with the span of its builder, in one write."""
    record = context.record
    found = rules.running(record.landing or Landing())
    reason = why.strip()
    if found is None or not reason:
        raise unreasoned(record.task.slug)
    gone = RepairEnded(at=context.world.now, why=reason)
    context.write(record, partial(rules.closed, why=reason, now=gone.at))
    return Ended(repair=replace(found, ended=gone))


def unreasoned(slug: str) -> Refusal:
    """The refusal of an end of the repair of the task `slug` with no reason of the
    builder's."""
    return Refusal(
        "repair-reason",
        f"the end of the owner's repair of {slug} needs the builder's reason",
        "give the builder's reason, in its words, with --none REASON",
    )


def said(outcome: object, _due: Due) -> str | None:
    """The session's line of the end of his repair with no commit."""
    if not isinstance(outcome, Ended):
        return None
    gone = outcome.repair
    why = gone.ended.why if gone.ended else ""
    return (
        f"the repair {repair_offer.shown(gone)!r} made no commit: {why}. The merge of "
        f"{gone.tip} is the owner's again."
    )


def at_stop(folder: Path, slug: str) -> bool:
    """Whether the end with no commit is of his Repair at the review's stop: no repair of his
    at the merge call runs, and a Repair at the stop is due."""
    state = places.workspace(folder).state
    landing = tasks.read(state, slug).landing or Landing()
    if rules.running(landing) is not None:
        return False
    return review_run.repairing(landing) is not None


def run(folder: Path, slug: str, why: str) -> Envelope:
    """`lem land repair SLUG --none REASON`: of his repair at the merge call, else of his
    Repair at the review's stop."""
    if at_stop(folder, slug):
        return stop_repair_end.run(folder, slug, why)
    hooks = merge_step.Hooks(admits=ending, said=said)
    return merge_step.landed(folder, slug, STEP, partial(noned, why=why), hooks)
