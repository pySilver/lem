"""Who the board server merges a task for (`board/duties/merge.py`, `merger_of`): none while a
release hold stops the task, while a merge call waits in the forge's queue, or while this server
runs the task's merge; else the merge agent, when its read says merge, also while the forge calls
the request conflicting at a head that is not the tip Lem proposed."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.records import MOMENT
from lem.app.owner import forge
from lem.board.duties import merge as duty
from lem.records.holds import ReleaseHold
from lem.records.landing.merge import MergeAccepted
from unit.owner.looked import TIP, opened, proposed, read

if TYPE_CHECKING:
    from lem.records.landing.merge import Merger
    from lem.records.record import Record

SLUG = "gift-note"
LOOK = forge.Look()


def agents() -> Record:
    """An open green task whose read of the proposed tip says merge: the merge agent's."""
    return opened(SLUG, proposed=proposed(), reads=(read("merge"),)).record


def task_with(found: Record, **fields: object) -> Record:
    """`found` with the task's `fields` over it."""
    return replace(found, task=replace(found.task, **fields))


def landing_with(found: Record, **fields: object) -> Record:
    """`found` with the landing's `fields` over it."""
    landing = found.landing
    assert landing is not None
    return replace(found, landing=replace(landing, **fields))


def conflicting(head: str = TIP) -> forge.Look:
    """The forge's last look, which calls the task's pull request conflicting at `head`."""
    seen = forge.Seen(head=head, mergeable=forge.CONFLICTING)
    return forge.Look(seen={SLUG: seen})


QUEUED = MergeAccepted(tip=TIP, at=MOMENT, queued="2", by="merger", via="server")
RELEASE = ReleaseHold(began="0.4.1", running="0.4.27", say="two back", since=MOMENT)
# Each task, the forge's last look, the merges this server runs, and whom it merges for.
MERGERS: dict[str, tuple[Record, forge.Look, frozenset[str], Merger | None]] = {
    "the merge agent's read says merge": (agents(), LOOK, frozenset(), "merger"),
    "a release two back": (task_with(agents(), hold=RELEASE), LOOK, frozenset(), None),
    "a queue receipt": (
        landing_with(agents(), accepted=QUEUED),
        LOOK,
        frozenset(),
        None,
    ),
    "this server runs its merge": (agents(), LOOK, frozenset({SLUG}), None),
    "a conflict at another head": (
        agents(),
        conflicting("e" * 40),
        frozenset(),
        "merger",
    ),
}


@pytest.mark.parametrize("row", MERGERS)
def test_merge_duty_names_whom_the_server_merges_for(row: str) -> None:
    record, look, running, merger = MERGERS[row]
    assert duty.merger_of(record, look, running) == merger
