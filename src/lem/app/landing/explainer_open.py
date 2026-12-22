"""What keeps the pull request from green, as `lem land explainer` gives it to the builder of the
merge page while the landing prepares: the reasons `propose` puts first, from the same
functions on the same facts, since the page is the step just before `propose`.

They are the reasons of `propose.made`, with the careful reasons of `propose_careful.why`, on
the branch's facts that `propose_seen.gathered` reads for them (the paths the branch changes
and Lem's settings as it changes them, `propose_seen.branch`) and on the world of the tip now.
No reason reads the notes of the pull request, so the page waits on none. The world is read
with no fetch of origin, as the edit of the pull request's text reads it (`text_now.py`): the
landing's step that named the page fetched it. Never `merge_texts.reasons_now`, which reads the
proposal on record and so cannot see an edit of Lem's settings before the first proposal.
"""

from typing import TYPE_CHECKING

from lem.app.landing import frame, propose_seen
from lem.app.landing import world as worlds
from lem.model.landing import green_shown, propose, propose_careful

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.record import Record
    from lem.store.places import Workspace


def reasons_of(context: frame.Context) -> tuple[str, ...]:
    """The reasons the proposal of the tip of `context`'s world would not be green, in the
    order `propose` puts them first and in the words of the pull request
    (`green_shown.shown`); none when it would be green."""
    record, world = context.record, context.world
    facts = propose_seen.branch(context, propose_seen.span(context))
    careful = propose_careful.why(record, facts, world.feature)
    return green_shown.shown(record, propose.made(record, world, careful).reasons)


def reasons(workspace: Workspace, record: Record, now: Moment) -> tuple[str, ...]:
    """The reasons of the task of `record` now (`reasons_of`), on the world read with no
    fetch."""
    ports = frame.bound(workspace)
    found = worlds.gather(ports, workspace, record, now, fetch=False)
    context = frame.Context(
        ports=ports, workspace=workspace, record=record, world=found
    )
    return reasons_of(context)
