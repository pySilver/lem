"""GitHub's refusal of the merge call for a head behind its base, written down
(`model/landing/behind_kept.py`): no intent and no refusal kept, the owner's own word standing as
his approval, and the step's refusal, whose fix is the new round onto the new base.
"""

from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.landing import behind_kept, merge_approval

if TYPE_CHECKING:
    from lem.app.landing.frame import Context
    from lem.model.landing.merge_asked import Asked
    from lem.ports.forge_facts import MergeBehind
    from lem.records.base import Moment
    from lem.records.record import Record


def kept(record: Record, *, asked: Asked, now: Moment) -> Record:
    """The record with what GitHub's refusal for a head behind its base leaves."""
    return replace(record, landing=behind_kept.behind(record, asked, now))


def refusal(record: Record, said: str) -> Refusal:
    """The step's refusal of a merge GitHub refused for a head behind its base (`said`, in
    gh's words), from the record written after it."""
    slug = record.task.slug
    landing = record.landing
    tip = landing.proposed.tip if landing and landing.proposed else ""
    fix = f"the task goes onto the new base and runs its checks: lem land next {slug}"
    if merge_approval.stands(record).standing is not None:
        fix = (
            f"{fix}; the owner's approval of {slug} stands, and its green run merges "
            "with no second approval"
        )
    words = said.rstrip(".")
    return Refusal(
        "behind",
        f"GitHub refused the merge of {tip}, as its head is behind its base ({words}): "
        "nothing was merged",
        fix,
    )


def behind(
    context: Context, record: Record, said: tuple[MergeBehind, Asked]
) -> Refusal:
    """Write what GitHub's refusal for a head behind its base leaves (`said`: the answer and
    the merge asked for), and give the step's refusal."""
    outcome, asked = said
    write = partial(kept, asked=asked, now=context.world.now)
    return refusal(context.write(record, write), outcome.said)
