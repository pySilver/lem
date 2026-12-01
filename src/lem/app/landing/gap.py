"""`lem land gap`: the task's one gap round (`model/landing/merge_gap.py`).

The step is due when the merge agent's read of the proposed tip calls the owner only to name a
gap a builder can close, in a careful change whose `branch.careful` says `agent`. It writes the
gap round on the task's record before the builder starts, with the start of the span of the
builder of the close of a gap in the same write, and names next the builder, with the gap as its
job and the merge agent's review that names it. While that span is open, the gap stays the
session's and "Waits for you" shows no merge for the owner. The builder's commit moves the tip,
and `lem land next` then names a new round: the checks, the review and a fresh merge agent on
the new tip. The session runs that round's `start` before it ends the span, so that no merge of
the old tip reaches the owner between the two. A builder that ends with no commit leaves the
read where it was, and once its span ends the round on record makes it the owner's wait: a
second gap of the task is never a second builder.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.landing import merge_step
from lem.app.landing.mergeread import REVIEW
from lem.kernel.envelope import Envelope, Next
from lem.kernel.errors import Refusal
from lem.model.landing import merge_gap, mergeread
from lem.records.base import Frozen
from lem.records.landing.propose import GapRound
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.frame import Context

# The standing text of the builder's job, by its place in the plugin.
JOB = 'prompts/landing.md, "The close of a gap"'


class Gapped(Frozen, frozen=True, kw_only=True):
    """The gap round on record, and the merge agent's review that names the gap, by its
    whole path: the read's own review file, which `merge-review.md` may not hold yet after a
    stop between the read's record and that file (`app/landing/mergeread.py:act`)."""

    gap_round: GapRound
    review: str


def opened(context: Context) -> Gapped:
    """Write the gap round of the read that names the gap; refused when no read names one
    that is due."""
    landing = context.record.landing or Landing()
    read = merge_gap.due(landing, mergeread.latest(landing, context.world.base_tree))
    if read is None:
        slug = context.record.task.slug
        raise Refusal(
            "no-gap",
            f"no read of the merge agent names a gap of {slug} that a builder closes",
            f"lem land next {slug}",
        )
    made = merge_gap.round_of(read, context.world.now)
    context.write(context.record, partial(merge_gap.begun, gap_round=made))
    review = context.folder / (read.review or REVIEW)
    return Gapped(gap_round=made, review=str(review))


def told(slug: str, outcome: object) -> Next | None:
    """After the round: the builder, with the gap as its job and the review that names it."""
    if not isinstance(outcome, Gapped):
        return None
    gap = outcome.gap_round.gap
    return Next(
        act="spawn",
        job=merge_gap.STEP,
        command=f"lem land next {slug}",
        paths=(outcome.review,),
        why=(
            f"a builder closes the gap the merge agent named, as {JOB} says: {gap}; it "
            f"commits on the task's branch. Its span started with this step. When it "
            f"replies with a commit, lem land next {slug} names the new round: run lem "
            f"land start {slug} first, and only then lem task span {slug} builder end "
            f'--job "{merge_gap.BUILDER}", then the rest of the round: the checks, the '
            f"review and a fresh merge agent on the new tip. When it committed nothing, "
            f"end the span first, then do what lem land next {slug} names"
        ),
    )


def run(folder: Path, slug: str) -> Envelope:
    """`lem land gap SLUG`."""
    hooks = merge_step.Hooks(told=partial(told, slug))
    return merge_step.landed(folder, slug, merge_gap.STEP, opened, hooks)
