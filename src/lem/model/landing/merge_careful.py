"""Whether a request is careful, and who merges a careful change (`merge.py`).

A careful change is the owner's to merge on his own careful word, whatever the settings say,
and on any other careful mark while `branch.careful` says `owner`, Lem's default; where it says
`agent`, the merge agent merges a careful change it finds right. The landing's world carries the
settings it read. The owner list has no world: it passes what it read itself (`Known`), or
nothing, and then the proposal's actor says what the settings were when it was proposed.
"""

from typing import TYPE_CHECKING, Literal

from lem.model.landing import careful_words
from lem.records.base import Frozen
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.record import Record

type Careful = Literal["owner", "agent"]

OWNER: Careful = "owner"


class Known(Frozen, frozen=True, kw_only=True):
    """What the owner list read of the settings, for a merge rule with no world: who lands,
    whether only the developer's own files make him the owner, who lands a careful change, and
    whether a part names the task (a feature). None where it did not read the settings."""

    land: Literal["agent", "owner"] | None = None
    own_land: bool = False
    careful: Careful | None = None
    feature: bool = False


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


def holds(*, marked: bool, owner_said: bool, setting: Careful) -> bool:
    """Whether a careful request is the owner's to merge: always on his own careful word
    (`owner_said`), and for any other careful mark (`marked`) while `branch.careful` says
    `owner`."""
    return owner_said or (marked and setting == OWNER)


def owner_merges(
    record: Record, world: World | None = None, given: Careful | None = None
) -> bool:
    """Whether the request is careful in a way that makes the owner merge it, by the world's
    settings, else what the caller read (`given`), else the proposal's actor (`setting`)."""
    return holds(
        marked=careful(record),
        owner_said=record.task.owner_careful is not None,
        setting=setting(record.landing or Landing(), world, given),
    )


def setting(landing: Landing, world: World | None, given: Careful | None) -> Careful:
    """Who merges a careful change by the settings: the world's, else what the caller read,
    else what the proposal's actor says (the merge agent acts on a careful proposal only where
    the settings said `agent` when it was made), else the owner."""
    if world is not None:
        return world.rules.careful
    if given is not None:
        return given
    proposed = landing.proposed
    return "agent" if proposed and proposed.who_acts == "merger" else OWNER
