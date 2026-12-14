"""`merge`: the merge of the open pull request, by the merge agent or on the owner's word
(`landing.md` C, "In `open`"; D, the standing merge and the safe read; H 2).

A merge is an intent written before the forge's call; under the merge lock an intent on record
is reconciled before any new call (`reconcile.py`), and the evidence is read again
(`merge_evidence.py`). The merge agent merges a green request, which the newest review made the
careful call on, where the settings let it, on its read's `merge` for the tip and base, careful
or not, and never one the owner said he reviews before the merge (`Task.owner_review`) nor one
that runs without him (`way.autonomous`), which the rule reads from the record under the merge
lock, before an intent goes on record, nor a tip that an earlier read called the owner on
(`kept_read.called`). That rule is `merge_authority.py`, apart from the merge's evidence.
The owner's word merges the tip he saw (`merge_asked.py`). On a moved base, it stands while the
rebased change takes its checks. While another task holds the front of the merge line, no merge
of this one goes (`merge_front.py`), whoever asks, and its next step is the wait that names that
task; the owner's own word refused for it stands, as his approval in the line. While the owner's
repair at the merge call of the proposed tip has not ended, nothing merges that tip, his own word
neither (`owner_repair.py`).
`branch.history` squashes the branch into one commit, or lands its own commits (a rebase on the
forge). A feature is the owner's to merge, as one squashed commit, and not while an open pull
request goes into its branch (`feature.py`).
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.landing import (
    feature,
    kept_read,
    merge_approval,
    merge_asked,
    merge_authority,
    merge_call,
    merge_evidence,
    merge_gap,
)
from lem.model.landing.front_refusal import refusal as front_refusal
from lem.model.landing.merge_approval_given import given
from lem.model.landing.merge_standing import word
from lem.model.landing.owner_repair import refusal as repair_refusal
from lem.model.landing.owner_repair import session_step as repair_step
from lem.model.landing.world import Due, Merger, World
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.records.landing.propose import MergeRead, Proposed
    from lem.records.record import Record

STEP = "merge"
# The rule of who may merge and its reasons (`merge_authority.py`), by their names here too.
authority = merge_authority.authority
OWNER: Merger = merge_authority.OWNER
CALLS = merge_authority.CALLS
NOT_GREEN = merge_authority.NOT_GREEN
NO_CALL = merge_authority.NO_CALL
REVIEWS = merge_authority.REVIEWS
WITHOUT = merge_authority.WITHOUT
LAND_OWNER = merge_authority.LAND_OWNER
LAND_OWN = merge_authority.LAND_OWN
CALLED = merge_authority.CALLED
MOVED = merge_authority.MOVED


def who(world: World, reasons: tuple[str, ...], *, reviews: bool = False) -> Merger:
    """Who merges a proposal: the merge agent for a green request the settings let it merge
    that is no feature and that the owner did not say he reviews (`reviews`), careful or not,
    else the owner."""
    if reviews or reasons or world.rules.land == OWNER or world.feature is not None:
        return OWNER
    return "merger"


def kept(record: Record, world: World) -> MergeRead | None:
    """The read kept on origin's base as it is now, which no read covers (`kept_read.kept`),
    with the reasons the landing rules give the merge to the owner with no verdict, as `world`
    gives them; None when none is kept there."""
    owners = authority(record, world, verdict=False) is not None
    return kept_read.kept(record.landing or Landing(), world.base_tree, owners=owners)


def due(record: Record, world: World) -> Due:
    """The merge, and who merges it: the merge agent, the owner's standing merge, which the
    board's server carries out, or the owner's word; in place of his word, in a careful change,
    the gap a builder closes that a read names when nothing but its call makes him merge
    (`merge_gap.py`), and the wait while its builder works. The gap is the one the read that
    counts names: the read that covers origin's base, else the read kept there. While another
    task holds the front of the merge line, for which `decide` refuses every merge, the wait
    that names that task (`front_wait`) comes in place of each merge; the gap and its builder's
    wait stay as they are, since the gap's builder reads no base."""
    found = lined(record, world)
    if found.step != STEP:
        return found
    return front_wait(record, world) or found


def front_wait(record: Record, world: World) -> Due | None:
    """The wait of this task's merge while another task holds the front of the merge line, in
    the words of the merge's refusal for it (`front_refusal.refusal`), which name that task and
    say whether the owner's approval stands; None while no other task holds it."""
    standing = merge_approval.stands(record, world).standing is not None
    refused = front_refusal(record, world, stands=standing)
    if refused is None:
        return None
    return Due(step="wait", why=f"{refused.why}; {refused.fix}")


def lined(record: Record, world: World) -> Due:
    """The merge step of `due`, or the gap and its builder's wait, as if no other task held
    the front of the merge line; first of all, while the owner's repair at the merge call of
    the proposed tip has not ended, the wait for it (`owner_repair.session_step`), since
    nothing merges that tip meanwhile."""
    repairing = repair_step(record)
    if repairing is not None:
        return repairing
    why = authority(record, world)
    if why is None:
        return Due(step=STEP, why="the merge agent's read says merge", by="merger")
    if merge_approval.stands(record, world).standing is not None:
        slug = record.task.slug
        return Due(
            step=STEP,
            why=(
                "the owner's merge stands: the board's server merges it "
                f"(lem land merge {slug} --by owner --via server --standing)"
            ),
            by=OWNER,
            standing=True,
        )
    if why == CALLS:
        # no reason of the owner's: a reason of his comes before the call
        landing = record.landing or Landing()
        step = merge_gap.session_step(
            record, kept_read.counts(landing, world.base_tree, owners=False)
        )
        if step is not None:
            return step
    return Due(step=STEP, why=f"the owner merges it: {why}", by=OWNER)


def opened(record: Record) -> Refusal | Proposed:
    """The proposal of an open task, or why there is none to merge."""
    slug, status = record.task.slug, record.task.status
    proposed = (record.landing or Landing()).proposed
    if status != "open" or proposed is None:
        return Refusal(
            "status",
            f"{slug} is {status}, with no open pull request",
            f"lem land next {slug}",
        )
    return proposed


def merger_refusal(
    record: Record, world: World, asked: merge_asked.Asked
) -> Refusal | None:
    """Why the merge agent may not merge what it asks to: no authority of its own."""
    if asked.by == OWNER:
        return None
    why = authority(record, world)
    if why is None:
        return None
    return Refusal(
        "merger-rule",
        f"the merge agent may not merge: {why}",
        "the owner merges it, on his word",
    )


def decide(
    record: Record, world: World, asked: merge_asked.Asked, checks_tree: str
) -> Refusal | merge_call.Merging:
    """The merge to call for `asked`, or why it may not go to the forge with the world as it
    is now; `checks_tree` is the tree of the base the checks ran on. What was asked (the tip
    the owner saw, his standing merge) is checked before any evidence, so that no refusal of
    an ask that does not hold can keep his merge standing (`main:land.cmd_merge`); then, for
    the owner's merge, his repair at the merge call of that tip while it has not ended
    (`owner_repair.refusal`)."""
    proposed = merge_evidence.new_call_refusal(record) or opened(record)
    if isinstance(proposed, Refusal):
        return proposed
    asked_now = (
        merge_asked.refusal(record, world, asked)
        or feature.targeting(record, world)
        or repair_refusal(record, owner=asked.by == OWNER)
    )
    landing = record.landing or Landing()
    approved = asked.by == OWNER or given(landing) is not None
    refused = asked_now or (
        merge_evidence.forge_side(record, world, proposed)
        or merge_evidence.changed_tip(record, proposed, world.tip)
        or merge_evidence.base_side(record, world, checks_tree, approved=approved)
        or merge_evidence.covered(record, world, proposed.tip)
    )
    refused = (
        refused
        or merger_refusal(record, world, asked)
        or front_refusal(record, world, stands=word(asked) or asked.standing)
    )
    if refused is not None:
        return refused
    return merge_call.merging(record, world, asked, proposed.tip)
