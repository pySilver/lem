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


def runs_without(record: Record) -> bool:
    """Whether the task runs without the owner (`way.autonomous`), which makes its merge his
    whether or not his merge mark is on record yet: a night's task of Lem 0.4.26 proposed
    before the update has none until its next proposal."""
    return way.autonomous(record.task)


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
    """Whether the request is careful for a reason other than the owner's careful word: the
    shape, the plan's call, the review's standing call, or a proposal made without his word
    that says careful. A read of the merge agent made before his word was in a careful change
    only for such a reason (`kept_read.calls`). A proposal made with his word counts as his
    word alone, since it keeps no other reason apart: a gap call before his word is then the
    owner's call."""
    landing = record.landing or Landing()
    proposed, task = landing.proposed, record.task
    return (
        bool(proposed and proposed.careful and not proposed.owner_careful)
        or bool(task.shape and task.shape.careful)
        or bool(task.plan and task.plan.careful)
        or careful_words.called(landing) is not None
    )
