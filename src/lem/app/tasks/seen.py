"""`lem task seen`: the owner's Seen of a careful change that the merge agent merged, which ends
its row "Read what merged" of what waits for him (`model/owner/merged.py`). The board's "Seen"
makes the same write, from where he pressed it.

The Seen is one write: its moment on the landing (`Landing.seen`) and his act in the journal,
from which retention counts the days the task keeps its files. A second Seen writes nothing new
and says when the first was; a task with no careful change that the merge agent merged is
refused. A task begun two releases back takes its Seen too, as a command that only writes the
end of a task does (`app/tasks/release.py`): the Seen ends the row, which no resume could.
"""

from functools import partial
from typing import TYPE_CHECKING, Literal

from msgspec.structs import replace

from lem.app.decisions import writing
from lem.app.tasks import release
from lem.kernel import clock, errors
from lem.records.base import Frozen, Moment
from lem.records.journal.task import OwnerAct
from lem.store import places
from lem.store.retention import careful_merge

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

type Via = Literal["local", "door", "session"]

ACT = "seen"


class Seen(Frozen, frozen=True, kw_only=True):
    """What the Seen did: the task, the moment of the owner's Seen, whether he had given it
    before, and what he reads."""

    task: str
    seen: Moment
    already: bool = False
    says: str


def marked(record: Record, *, now: Moment, via: Via) -> Record:
    """The record with the owner's Seen on its landing and his act in its journal."""
    landing = record.landing
    if landing is None:
        return record
    entry = OwnerAct(at=now, act=ACT, via=via)
    return replace(
        record,
        landing=replace(landing, seen=now),
        journal=(*record.journal, entry),
    )


def unchanged(record: Record) -> Record:
    """The record as it is: a second Seen writes nothing new."""
    return record


def seeing(record: Record, *, now: Moment, via: Via) -> tuple[writing.Change, Seen]:
    """The write of the Seen of this revision, and what it says; refused for a task with no
    careful change that the merge agent merged."""
    slug = record.task.slug
    landing = record.landing
    if not careful_merge.merged_careful(record) or landing is None:
        raise errors.Refusal(
            "no-careful-merge",
            f"{slug} has no careful change that the merge agent merged",
            "lem waiting lists each careful change the merge agent merged, in `merged`",
        )
    if landing.seen is not None:
        said = (
            f"the owner saw what merged in {slug} before; nothing waits for him of it"
        )
        return unchanged, Seen(task=slug, seen=landing.seen, already=True, says=said)
    said = f"what merged in {slug} is seen: its row of what waits for the owner is gone"
    change = partial(marked, now=now, via=via)
    return change, Seen(task=slug, seen=now, says=said)


def seen(folder: Path, slug: str, *, via: Via = "session") -> Seen:
    """Write the owner's Seen of the careful change the merge agent merged in `slug`."""
    where = places.workspace(folder)
    release.checked(where.state, slug, ends=True)
    make = partial(seeing, now=clock.now(), via=via)
    return writing.written(where.state, slug, make)
