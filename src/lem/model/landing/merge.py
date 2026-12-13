"""`merge`: the merge of the open pull request, by the merge agent or on the owner's word
(`landing.md` C, "In `open`"; D, the standing merge and the safe read; H 2).

A merge is an intent written before the forge's call; under the merge lock an intent on record
is reconciled before any new call (`reconcile.py`), and the evidence is read again
(`merge_evidence.py`). The merge agent merges a green request, which the newest review made the
careful call on, where the settings let it, on its read's `merge` for the tip and base, careful
or not, and never one the owner said he reviews before the merge (`Task.owner_review`) nor one
that runs without him (`way.autonomous`), which the rule reads from the record under the merge
lock, before an intent goes on record, nor a tip that an earlier read called the owner on
(`kept_read.called`).
The owner's word merges the tip he saw (`merge_asked.py`). On a moved base, it stands while the
rebased change takes its checks. While another task holds the front of the merge line, no merge
of this one goes (`merge_front.py`), whoever asks, and its next step is the wait that names that
task; the owner's own word refused for it stands, as his approval in the line.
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
    merge_call,
    merge_careful,
    merge_evidence,
    merge_gap,
)
from lem.model.landing.front_refusal import refusal as front_refusal
from lem.model.landing.merge_approval_given import given
from lem.model.landing.merge_approval_keys import not_green
from lem.model.landing.merge_standing import word
from lem.model.landing.review import newest
from lem.model.landing.world import Due, Merger, World
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.records.landing.propose import MergeRead, Proposed
    from lem.records.record import Record

STEP = "merge"
NOT_GREEN = "the request is not green, so the owner merges it"
NO_CALL = "no review that answered made the careful call for this change"
REVIEWS = "the owner said he reviews this one before the merge"
WITHOUT = "the task ran without the owner, so he reviews it before the merge"
LAND_OWNER = 'branch.land is "owner" in .lem/settings.toml: the owner merges every task'
LAND_OWN = (
    'the owner\'s own settings make each merge his: branch.land is "owner" in his home or '
    "local file, not in .lem/settings.toml"
)
# The words of the settings that make every merge the owner's, at the index of whether only the
# developer's own files say so (`merge_careful.own_land`): the project's file, or his own.
LAND_SAID = (LAND_OWNER, LAND_OWN)
CALLS = "the merge agent's read of this tip and base calls the owner"
CALLED = "an earlier read of the merge agent of this tip called the owner"
RESOLVED = (
    "the merge was the owner's before a builder resolved its conflict with the base, and the "
    "request is careful"
)
MOVED = "the criteria changed since the pull request was proposed"
OWNER: Merger = "owner"
KNOWN_NONE = merge_careful.Known()


def who(world: World, reasons: tuple[str, ...], *, reviews: bool = False) -> Merger:
    """Who merges a proposal: the merge agent for a green request the settings let it merge
    that is no feature and that the owner did not say he reviews (`reviews`), careful or not,
    else the owner."""
    if reviews or reasons or world.rules.land == OWNER or world.feature is not None:
        return OWNER
    return "merger"


def authority(
    record: Record,
    world: World | None = None,
    *,
    verdict: bool = True,
    known: merge_careful.Known = KNOWN_NONE,
) -> str | None:
    """Why the merge agent may not merge, or None when it may (`main:land.merger_refusal`): a
    feature, a task that runs without him (`way.autonomous`), mark or not, the owner's word
    that he reviews this one (`Task.owner_review`), the reasons it is not green read again now
    (the round's from the proposal while a round runs, `not_green`), no careful call, the
    settings, an earlier read of the tip that called him (`kept_read.called`), which no later
    read of any base undoes, a careful request whose merge was his before a builder's
    resolution of a conflict moved its proposed tip (`kept_read.before_resolution`: his
    approval on record then, or a read of the tip before it that called him), and, with
    `verdict`, the read that counts on origin's base now (`kept_read.counts`: the read that
    covers it, else the read kept there), one read for the tip and that base, which an open
    gap round on the tip holds (`merge_gap.held`). A careful request is no reason by itself.
    Without `verdict` it is what the merge agent's brief says before it reads. With no world,
    the owner list passes what it read of the settings (`known`): who lands, and whether a part
    names the task. Who lands is `branch.land` as the team's, the local and the developer's
    home file join, and its words say whose file it is (`merge_careful.own_land`). This is the
    one place that decides whether the merge agent may merge: the server's merge, the merge
    under its lock, the owner's wait and the merge agent's brief all ask it."""
    landing = record.landing or Landing()
    last = newest(landing)
    # the read that counts with no reason of the owner's, since each such reason comes first
    read = kept_read.counts(landing, world.base_tree if world else None, owners=False)
    current_land = world.rules.land if world else known.land
    found = (
        (known.feature or bool(world and world.feature is not None), feature.OWNER),
        (merge_careful.runs_without(record), WITHOUT),
        (record.task.owner_review is not None, REVIEWS),
        (landing.proposed is None or not_green(record, world), NOT_GREEN),
        (merge_asked.contract_moved(record), MOVED),
        (last is None or last.careful is None, NO_CALL),
        (
            bool(landing.proposed and landing.proposed.who_acts == OWNER)
            if current_land is None
            else current_land == OWNER,
            LAND_SAID[merge_careful.own_land(world, known)],
        ),
        (
            kept_read.called(landing, careful=merge_careful.without_word(record))
            is not None,
            CALLED,
        ),
        (kept_read.resolved_his(record), RESOLVED),
        (verdict and (read is None or read.verdict != "merge"), CALLS),
        (verdict and merge_gap.held(landing, read), merge_gap.HELD),
    )
    return next((pair[1] for pair in found if pair[0]), None)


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
    the words of the merge's refusal for it (`merge_front.refusal`), which name that task and
    say whether the owner's approval stands; None while no other task holds it."""
    standing = merge_approval.stands(record, world).standing is not None
    refused = front_refusal(record, world, stands=standing)
    if refused is None:
        return None
    return Due(step="wait", why=f"{refused.why}; {refused.fix}")


def lined(record: Record, world: World) -> Due:
    """The merge step of `due`, or the gap and its builder's wait, as if no other task held
    the front of the merge line."""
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
    an ask that does not hold can keep his merge standing (`main:land.cmd_merge`)."""
    proposed = merge_evidence.new_call_refusal(record) or opened(record)
    if isinstance(proposed, Refusal):
        return proposed
    asked_now = merge_asked.refusal(record, world, asked) or feature.targeting(
        record, world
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
