"""Who the board server merges a task for (`board/duties/merge.py`, `merger_of`): none while a
hold stops the task, a merge call waits on the forge or in its queue, this server runs the merge
or the forge calls the request conflicting; none for a merge that is the owner's own act, by
one of his reasons with no approval of his that stands (`model/owner/merging.py`,
`proposed_wait`); the owner while his approval stands; else the merge agent."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.records import MOMENT
from lem.app.owner import forge
from lem.board.duties import merge as duty
from lem.model.criteria import contract
from lem.model.landing import merge_texts
from lem.records.holds import Parked, ReleaseHold
from lem.records.landing.merge import MergeAccepted, MergeIntent
from lem.records.landing.propose import Standing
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


def his() -> Record:
    """An open task that is not green, with a review must-fix, whose read says merge: one of
    his reasons makes its merge his, and no approval of his is on record."""
    owners = proposed(green=False, who="owner")
    return opened(SLUG, proposed=owners, reads=(read("merge"),)).record


def standing() -> Record:
    """The task of `his` with his approval standing for the proposed tip and its reasons."""
    found = his()
    digest = merge_texts.digest_of(
        merge_texts.reasons_now(found), contract.mark(found.task)
    )
    kept = Standing(tip=TIP, reasons_digest=digest, by_act="board", at=MOMENT)
    return landing_with(found, standing=kept)


def conflicting(head: str = TIP) -> forge.Look:
    """The forge's last look, which calls the task's pull request conflicting at `head`."""
    seen = forge.Seen(head=head, mergeable=forge.CONFLICTING)
    return forge.Look(seen={SLUG: seen})


INTENT = MergeIntent(tip=TIP, by="merger", via="server", at=MOMENT)
QUEUED = MergeAccepted(tip=TIP, at=MOMENT, queued="2", by="merger", via="server")
RELEASE = ReleaseHold(began="0.4.1", running="0.4.27", say="two back", since=MOMENT)
# Each task, the forge's last look, the merges this server runs, and whom it merges for.
MERGERS: dict[str, tuple[Record, forge.Look, frozenset[str], Merger | None]] = {
    "the merge agent's read says merge": (agents(), LOOK, frozenset(), "merger"),
    "his park": (
        task_with(agents(), hold=Parked(since=MOMENT)),
        LOOK,
        frozenset(),
        None,
    ),
    "a release two back": (task_with(agents(), hold=RELEASE), LOOK, frozenset(), None),
    "a merge call on record": (
        landing_with(agents(), intent=INTENT),
        LOOK,
        frozenset(),
        None,
    ),
    "a queue receipt": (
        landing_with(agents(), accepted=QUEUED),
        LOOK,
        frozenset(),
        None,
    ),
    "this server runs its merge": (agents(), LOOK, frozenset({SLUG}), None),
    "the server runs another task's merge": (
        agents(),
        LOOK,
        frozenset({"other"}),
        "merger",
    ),
    "a conflict at the proposed tip": (agents(), conflicting(), frozenset(), None),
    "a conflict at another head": (
        agents(),
        conflicting("e" * 40),
        frozenset(),
        "merger",
    ),
    "one of his reasons and no approval of his": (his(), LOOK, frozenset(), None),
    "his review word and no approval of his": (
        task_with(agents(), owner_review=MOMENT),
        LOOK,
        frozenset(),
        None,
    ),
    "his approval stands": (standing(), LOOK, frozenset(), "owner"),
}


@pytest.mark.parametrize("row", MERGERS)
def test_merge_duty_names_whom_the_server_merges_for(row: str) -> None:
    record, look, running, merger = MERGERS[row]
    assert duty.merger_of(record, look, running) == merger
