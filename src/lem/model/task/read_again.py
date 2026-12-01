"""A read of a request again (`lem task read` on a task with a shape, or the first read of a
task that goes on from a dropped one): what it keeps of the read before when it does not name
it, since a flag that is not given reads as no word, never as a "no".

A full read of 2026-12-01 found three ways to lose who wrote a request, each of which let Lem
approve a teammate's ticket in the owner's name: a read again without `--someone-else`, the first
read of a resumed request, and a read again that put a new criteria wait over the one whose
question holds the mark of the text the owner's page showed. `--owner-wrote` corrects a read
that said someone else wrote it. The fit of the owner's words to one open task holds for the
order and the tasks it was read for. The careful topics stay each read's own.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.task import owner_question, question_keys
from lem.records.base import Frozen
from lem.records.holds import OwnerHold
from lem.records.task import Shape

if TYPE_CHECKING:
    from lem.records.task import Task

# The owner holds under which the criteria wait for his yes (`model/criteria/waits.py`).
CRITERIA_WAITS = frozenset(("interview", "criteria"))
# The waits a read may ask for and keep that wait: none, or the criteria's own.
KEEPS_MARK = frozenset((None, "criteria"))


class Again(Frozen, frozen=True, kw_only=True):
    """What a read says or takes beyond its shape: that the owner wrote the request
    (`--owner-wrote`), the order and the tasks it names, and the shape of the dropped task
    this one goes on from."""

    owner_wrote: bool = False
    order: str | None = None
    after: tuple[str, ...] = ()
    origin: Shape | None = None


def kept(task: Task, given: Shape, again: Again) -> Shape:
    """The shape `given`, with who wrote the request and the fit kept from the read before
    where `given` does not name them; the type, its reason, the track, the careful topics and
    what comes next are its own."""
    return replace(
        given,
        fits=fits(task, given, again),
        someone_else=someone_else(task, given, again),
    )


def someone_else(task: Task, given: Shape, again: Again) -> bool:
    """Whether someone else wrote the request: no on `--owner-wrote`, yes on
    `--someone-else`, else as the read before said, or the dropped task's read for the first
    read of a task that goes on from it."""
    if again.owner_wrote:
        return False
    before = task.shape or again.origin
    return given.someone_else or bool(before and before.someone_else)


def fits(task: Task, given: Shape, again: Again) -> bool:
    """Whether the owner's words fit the one open task: yes on `--fits`, else as the read
    before said while the read names the same order and the same tasks."""
    before = task.shape
    same = again.order is not None and again.order == task.order
    return given.fits or bool(
        before and before.fits and same and set(again.after) == set(task.after)
    )


def marked_wait(task: Task, wait: str | None) -> OwnerHold | None:
    """The criteria wait whose question holds the mark of the text the owner's page showed,
    which a read again keeps when it asks no other wait of him (`wait`); None when there is
    none."""
    hold = task.hold
    if wait not in KEEPS_MARK or not isinstance(hold, OwnerHold):
        return None
    if hold.on not in CRITERIA_WAITS:
        return None
    key = owner_question.key_of("criterion", task.slug, hold.since)
    asked = question_keys.recorded(task, key)
    return hold if asked is not None and asked.digest is not None else None
