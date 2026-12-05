"""The edit of the pull request's text right after a decision of Lem's is written while a pull
request is on record (`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 2 and
decision 9 of the task): the command that wrote it (the owner's word on a task, `lem ask put` in a
task that goes alone, `lem decisions log --by lem`) runs `merge_text.edited` at once, not at the
next edit of the landing.

The text waits on record (`text_waits`) before the forge's call, and a failed edit stays due as
`merge_text.py` says: the merge agent's call to the owner waits while it does
(`model/owner/merge_calls.calling`), and the next such command, the merge review or Lem's board
server, at each look at the forge (`board/duties/text.py`), tries the edit again. The world is
read with no fetch of origin: the edit reads the pull request, not the base. A read of the world
that GitHub or git does not answer is a text that waits too: the record says so before the
command ends, so the call waits and the retry runs, though no newer text could be built yet.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import changes, frame, merge_notes, merge_text
from lem.app.landing import world as worlds
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.ports.faults import Unanswered
from lem.store import tasks

if TYPE_CHECKING:
    from lem.app.wiring import Ports
    from lem.records.record import Record
    from lem.store.places import Workspace


def proposed(record: Record) -> bool:
    """Whether a pull request of the task is on record and its landing did not end."""
    landing = record.landing
    if landing is None or landing.proposed is None:
        return False
    return landing.phase != "ended"


def edited(
    workspace: Workspace, slug: str, ports: Ports | None = None
) -> tuple[str, ...]:
    """Edit the pull request's text of the task `slug` to hold each line it wants now, with the
    ports `ports` (bound to their adapters when None); why its newer text waits, when the edit
    failed, and nothing when it held the lines or no pull request is on record."""
    record = tasks.read(workspace.state, slug)
    if not proposed(record):
        return ()
    bound = frame.bound(workspace) if ports is None else ports
    try:
        world = worlds.gather(bound, workspace, record, clock.now(), fetch=False)
    except Unanswered as error:
        fresh = tasks.read(workspace.state, slug)
        tasks.update(workspace.state, slug, due, fresh.revision)
        return (merge_notes.edit_refusal(record, error.said).why,)
    context = frame.Context(
        ports=bound, workspace=workspace, record=record, world=world
    )
    try:
        merge_text.edited(context, record)
    except Refusal as refusal:
        return (refusal.why,)
    return ()


def due(record: Record) -> Record:
    """The record with an edit of the pull request's text due, when none waits: the text it
    cites stands in for the newer one, which the next try builds and sends."""
    landing = record.landing
    offered = landing.proposed if landing else None
    if offered is None or offered.text_waits is not None:
        return record
    cited = offered.text or merge_text.named_of(record, "")
    return changes.landing(record, proposed=replace(offered, text_waits=cited))
