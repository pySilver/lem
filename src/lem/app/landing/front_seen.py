"""The task that holds the front of the merge line, for the world of an open pull request: read
from every task record of the workspace at each look, by the rule of
`model/landing/merge_front.py`, as the board's server reads it. A record that does not read
leaves the comparison short (`store/survey.py`); a release stop counts before any command
writes it (`app/owner/releases.py`). A task that prepares its landing does not read it."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.owner import releases
from lem.model.landing import merge_front
from lem.store import survey

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.landing.world import World
    from lem.records.record import Record


def gathered(state: Path, record: Record, world: World) -> World:
    """The world with the task that holds the front, when the task's pull request is open."""
    landing = record.landing
    if landing is None or landing.phase != "open":
        return world
    records, _ = survey.records(state)
    return replace(world, front=merge_front.front(releases.with_stops(records)))
