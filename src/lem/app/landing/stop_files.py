"""The items of the owner's answer "merge with the findings filed" to the stop after review rounds
that keep leaving a must-fix (`docs/plans/2026-12-07-review-rounds-stop-after-three.md`, task
5), before its push (`app/landing/stop_merge.py`): its gates, each a refusal before anything is
written, the items of the round's must-fix written and committed by the writers of `lem land
file`, and the session's lines.

The gates: a round the release before recorded with no list of its must-fix
(`stop_answer.unlisted`), a pull request on the branch that is not the task's own, which the push
would get around (`propose.adopted`), a branch Lem pushes nothing to (`invariants.protected`),
an unclean or off-branch worktree, and a tip the stopped review did not see (`stop_tip.py`).
Then one item of the backlog folder for each must-fix that no item holds yet, and one for each
file whose lowered bars the review does not all hold that no must-fix names by the bar's title
(`stop_merged.placed`), committed in one commit
(`filing_commits.commit_round`), and each place with the paths written on the record
(`filing.filed`), so that `Checked.items_after` holds them and the checks and the review cover the
commit by Git's proof. An item the disk refuses is a refusal that names it, its must-fix and the
cause, and the items written before it are removed. A run after a refused push finds each item by
its defect and writes none twice.
"""

from dataclasses import replace as with_context
from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import backlog, filing, filing_commits, propose_push, stop_tip
from lem.kernel.errors import Refusal
from lem.model.landing import (
    invariants,
    propose,
    review_run,
    start_said,
    stop_answer,
    stop_merged,
)
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.app.landing.frame import Context
    from lem.model.landing.filing import Placed
    from lem.records.landing.review import Reviewed
    from lem.records.record import Record

ANSWER = "lem land answer {0} --round {1} {2} --typed SENTENCE|--reply ID"
# What the proof of `ANSWER` is: the refusal wrote the stop's hold again, so an answer takes a
# word of the owner's given after it.
WORD = (
    "SENTENCE is one whole sentence of a message the owner typed in the session after this "
    "refusal, ID the id of his reply in the Inbox after it"
)
DIRTY = (
    "the worktree of {0} has a change nobody committed, where the items of the must-fix "
    "would be written"
)
AGAIN = (
    "a builder commits it in the project's form or removes it; then the owner answers "
    "again: {0}"
)
MERGED = (
    "The owner answered merge with the findings filed at round {round}: {filed} on {branch}, "
    "pushed at {tip}. lem land next {slug} names the next step. The proposal records whether "
    "the owner's answer covers its merge."
)
# What the items hold: the round's must-fix, and the files of lowered bars not held that no
# must-fix names by the bar's title, which a review of Lem 0.4.28 leaves out.
FILED = "its {0} must-fix are backlog items"
FILED_WITH_BARS = (
    "its {0} must-fix and the lowered bars of {1} more file(s) are {2} backlog items"
)
UNWRITTEN = 'the item {0} of the must-fix "{1}" could not be written: {2}'
KEPT = (
    " The items filed for its must-fix stay on the branch ({0}): the fix builder removes the "
    "item of each must-fix it fixes."
)


def gated(context: Context, number: int) -> Reviewed:
    """The review of round `number`, or the first refusal of `refusals` before anything is
    written."""
    landing = context.record.landing or Landing()
    review = review_run.rounds(landing)[number - 1]
    for found in refusals(context, review, number):
        if found is not None:
            raise found
    stale = stop_tip.refused(context, review, number)
    if stale is not None:
        raise stale
    propose_push.checked_tip(context)
    return review


def refusals(
    context: Context, review: Reviewed, number: int
) -> tuple[Refusal | None, ...]:
    """The gates of the merge answer to round `number`, in their order, each a refusal or
    None: its must-fix have no list, a pull request on the branch is somebody else's, the
    branch is one Lem pushes nothing to (rule 4 of `model/landing/invariants.py`), or the
    worktree is unclean or off the task's branch."""
    record, world = context.record, context.world
    adopted = propose.adopted(record, world)
    slug = record.task.slug
    dirty = Refusal(
        "dirty", DIRTY.format(slug), AGAIN.format(ANSWER.format(slug, number, "merge"))
    )
    return (
        stop_answer.unlisted(record, review, number),
        adopted if isinstance(adopted, Refusal) else None,
        invariants.protected(world.branch, world.rules, "pushes"),
        None if world.clean else dirty,
        start_said.off_branch(record, world)
        if world.clean and context.ports.git.branch_of(context.worktree) != world.branch
        else None,
    )


def written(
    context: Context, review: Reviewed, number: int
) -> tuple[Placed, tuple[str, ...]]:
    """The places of the must-fix of `review`, round `number`, and the paths of the items
    written for those that no item holds yet."""
    world = context.world
    shelf = backlog.shelf(context.ports.git, context.worktree, world.tip or "")
    today = world.now.date().isoformat()
    placed = stop_merged.placed(context.record, review, shelf, today)
    return placed, stored(context, placed, number)


def stored(context: Context, placed: Placed, number: int) -> tuple[str, ...]:
    """Write each item of `placed` into the worktree, and give their paths; an item the disk
    refuses (a full disk, a folder Lem may not write) is refused with its path, its must-fix
    and the cause, so that the stop's hold is written again with them, and the items written
    before it are removed, so that the owner's answer again finds the worktree clean."""
    again = ANSWER.format(context.record.task.slug, number, "merge")
    for place, pending in enumerate(placed.writes):
        try:
            filing_commits.wrote(context, (pending,))
        except OSError as error:
            for before in placed.writes[:place]:
                (context.worktree / before.path).unlink(missing_ok=True)
            cause = error.strerror or str(error)
            raise Refusal(
                "item-write",
                UNWRITTEN.format(pending.path, pending.defect.title, cause),
                "the owner or a builder removes the cause; then the owner answers again: "
                f"{again}",
            ) from error
    return tuple(each.path for each in placed.writes)


def committed(context: Context, number: int) -> Context:
    """Pass the gates, write and commit an item for each must-fix of round `number` that no
    item holds yet, record each place and the paths written, and give the context at the
    branch's new tip, after git shows it holds the item commit."""
    placed, done = written(context, gated(context, number), number)
    if placed.writes:
        tip = filing_commits.commit_round(
            context, placed.writes, placed.writes[0].round, filing_commits.MUST
        )
        stop_tip.committed(context, tip, placed.writes)
        context = with_context(context, world=replace(context.world, tip=tip))
    propose_push.checked_tip(context)
    record = context.write(
        context.record, partial(filing.filed, places=placed.filed, written=done)
    )
    return with_context(context, record=record)


def said(record: Record, number: int) -> str:
    """The session's line after the owner's merge answer to round `number` was kept."""
    landing = record.landing or Landing()
    review = review_run.rounds(landing)[number - 1]
    count = len(stop_merged.filed(landing, review))
    bars = len(stop_merged.to_file(review)) - len(review.must)
    filed = (
        FILED_WITH_BARS.format(len(review.must), bars, count)
        if bars
        else FILED.format(count)
    )
    return MERGED.format(
        round=number,
        filed=filed,
        branch=record.task.branch,
        tip=(landing.answers[-1].tip or "")[:9],
        slug=record.task.slug,
    )


def kept(paths: tuple[str, ...]) -> str:
    """The words after the owner's repair for the items the refused merge wrote."""
    return KEPT.format(", ".join(paths)) if paths else ""
