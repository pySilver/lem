"""The write of `lem decisions criterion SLUG ... --decision HELP`, HELP the owner's help on a
breaker: the change of the criterion and Lem's ask of his one Yes or No on it, in one write
(`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`, criterion 9 and decision 25;
`model/asks/change_ask.py`).

The ask's file is stored first, under the task's lock of asks, so its number is the task's next
one; then one write of the record holds the change and the ask, so a session that stops leaves
both or neither. A change that the criteria as they stand refuse is refused before the file is
stored. The ask's place has its own rule (`model/asks/place.py`): the task's session when the
owner typed his help there, else the task's thread in his Inbox (`change_put.py` sends it). An
ask that is a page, the change of a criterion with a chart on record or whose texts draw
(`model/asks/change_ask.py`), asks his approval: it carries the explainer the session names,
whose line its stored file holds under its title (`explained.py`), and it is refused without one
before its file is stored (`model/asks/explaining.py`): its place is his help's, which no word
read in the write moves.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.asks import explained, recorded, stored
from lem.app.decisions.writing import updated
from lem.app.tasks import release
from lem.kernel import clock, locks
from lem.model.asks import change_ask, explaining, made, place
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.decisions.criterion import Asked
    from lem.records.asks import Ask
    from lem.records.record import Record


def helped(state: Path, slug: str, decision: int | None) -> bool:
    """Whether `decision` is the owner's help on a breaker of the task `slug`."""
    return change_ask.helped(tasks.read(state, slug).task, decision)


def placed_ask(
    state: Path, record: Record, asked: Asked, named: explained.Named, *, typed: bool
) -> tuple[Ask, str]:
    """The task's next ask, of the change `asked`, with the explainer `named` names, in its
    place, the session when the owner typed his help there (`typed`), his Inbox otherwise; and
    its Markdown. Refused when it is a page with no explainer, or names one whose file is not
    there (`model/asks/explaining.py`)."""
    ask, text = change_ask.drafted(record, asked, clock.now())
    ask = explained.on(ask, named)
    slug = record.task.slug
    found = explained.found(places.task_folder(state, slug), ask.explainer)
    where = place.hold_place_of(talk=typed)
    return explaining.placed_in(ask, slug, where, found=found, approval=True), text


def stored_ask(
    state: Path, record: Record, asked: Asked, named: explained.Named, *, typed: bool
) -> Ask:
    """The ask of `placed_ask`, its file stored with the explainer's line of its place under
    its title, and its digest."""
    ask, text = placed_ask(state, record, asked, named, typed=typed)
    slug = record.task.slug
    folder = places.task_folder(state, slug)
    shown = explained.shown_in(text, (slug, folder), named, inbox=not typed)
    return made.bound(
        ask, stored.stored_in(shown, folder, ask), replaces=None, criteria=None
    )


def written(
    state: Path,
    slug: str,
    asked: Asked,
    *,
    typed: bool,
    named: explained.Named = explained.NONE,
) -> Record:
    """The change `asked` and its ask on record in one write, in the ask's place: the session
    when the owner typed his help there (`typed`), his Inbox otherwise; the ask with the
    explainer `named` names."""
    folder = places.task_folder(state, slug)
    with locks.held(folder / recorded.LOCK):
        record = release.checked(state, slug)
        change_ask.checked(record, asked, clock.now())
        ask = stored_ask(state, record, asked, named, typed=typed)
        write = partial(change_ask.made_with, asked=asked, ask=ask, now=clock.now())
        return updated(state, slug, write)
