"""The write of `lem decisions criterion SLUG ... --decision HELP`, HELP the owner's help on a
breaker: the change of the criterion and Lem's ask of his one Yes or No on it, in one write
(`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`, criterion 9 and decision 25;
`model/asks/change_ask.py`).

The ask's file is stored first, under the task's lock of asks, so its number is the task's next
one; then one write of the record holds the change and the ask, so a session that stops leaves
both or neither. A change that the criteria as they stand refuse is refused before the file is
stored. The ask's place has its own rule (`model/asks/place.py`): a line in the task's session
when the owner typed his help there, else the task's thread in his Inbox (`change_put.py` sends
it).
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.asks import recorded, stored
from lem.app.decisions.writing import updated
from lem.app.tasks import release
from lem.kernel import clock, locks
from lem.model.asks import change_ask, made, place
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.decisions.criterion import Asked
    from lem.records.asks import Ask
    from lem.records.record import Record


def helped(state: Path, slug: str, decision: int | None) -> bool:
    """Whether `decision` is the owner's help on a breaker of the task `slug`."""
    return change_ask.helped(tasks.read(state, slug).task, decision)


def stored_ask(state: Path, record: Record, asked: Asked) -> Ask:
    """The task's next ask, of the change `asked`, with its file stored and its digest."""
    ask, text = change_ask.drafted(record, asked, clock.now())
    folder = places.task_folder(state, record.task.slug)
    digest = stored.stored(text, folder, folder, ask)
    return made.bound(ask, digest, replaces=None, criteria=None)


def written(state: Path, slug: str, asked: Asked, *, typed: bool) -> Record:
    """The change `asked` and its ask on record in one write, in the ask's place: the session
    when the owner typed his help there (`typed`), his Inbox otherwise."""
    folder = places.task_folder(state, slug)
    with locks.held(folder / recorded.LOCK):
        record = release.checked(state, slug)
        change_ask.checked(record, asked, clock.now())
        ask = stored_ask(state, record, asked)
        where = place.hold_place_of(talk=typed)
        write = partial(
            change_ask.made_with, asked=asked, ask=ask, now=clock.now(), where=where
        )
        return updated(state, slug, write)
