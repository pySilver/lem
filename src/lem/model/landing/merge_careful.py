"""Whether a request is careful, which the merge reads for the gap a builder may close
(`merge_gap.py`), and what the owner list read of the settings for the merge rule (`merge.py`).

A careful request gets the project's full review; it does not make the merge the owner's by
itself. Who merges is `branch.land`, the owner's word that he reviews the task, a task that runs
without him, and what is not green (`merge.authority`). The owner list has no world: it passes
what it read itself (`Known`), or nothing.
"""

from typing import TYPE_CHECKING, Literal

from lem.model.landing import careful_words
from lem.model.owner import way
from lem.records.base import Frozen
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.record import Record


class Known(Frozen, frozen=True, kw_only=True):
    """What the owner list read of the settings, for a merge rule with no world: who lands,
    whether only the developer's own files make him the owner, and whether a part names the
    task (a feature). None where it did not read the settings."""

    land: Literal["agent", "owner"] | None = None
    own_land: bool = False
    feature: bool = False


def own_land(world: World | None, known: Known) -> bool:
    """Whether only the developer's own settings make every merge the owner's, which the
    project's file does not join: the words of `merge.authority` say whose file it is. With
    no world, what the owner list read (`known`)."""
    return world.rules.own_land if world else known.own_land


def runs_without(record: Record, world: World | None = None) -> bool:
    """Autonomous work requires the owner, except a verified link correction.
    The board can display saved proof. The merge needs fresh proof of the same change."""
    proposal = record.landing.proposed if record.landing else None
    if not proposal or not proposal.link_case or careful(record):
        return way.autonomous(record.task)
    if world is None:
        return False
    return (
        not world.link_case or proposal.tip != world.tip or proposal.base != world.base
    )


def careful(record: Record) -> bool:
    """Whether the proposal, the shape, the review's standing call or the owner's word makes
    the request careful. The review's call is read as the proposal reads it now
    (`careful_words.called`), so a proposal saved before that reading counts it too."""
    landing = record.landing or Landing()
    proposed, shape = landing.proposed, record.task.shape
    return (
        bool(proposed and proposed.careful)
        or bool(shape and shape.careful)
        or careful_words.called(landing) is not None
        or record.task.owner_careful is not None
    )


def without_word(record: Record) -> bool:
    """Was the change careful apart from his word? Check shape, plan, review and a careful proposal
    made without that word. A proposal with it keeps no separate reason, so it cannot make an
    earlier gap call the session's (`kept_read.calls`).
    """
    landing = record.landing or Landing()
    proposed, task = landing.proposed, record.task
    return (
        bool(proposed and proposed.careful and not proposed.owner_careful)
        or bool(task.shape and task.shape.careful)
        or bool(task.plan and task.plan.careful)
        or careful_words.called(landing) is not None
    )
