"""The criteria's ask written before its send (`docs/plans/2026-12-04-questions-on-plannotator.md`,
"The criteria answer"): drafted from the task's `criteria.md` (`criteria_draft.py`), stored once as
`ask/ID/question.md` with the copy of the criteria beside it, bound to the wait that stands, and
kept in the record, where each older criteria's ask that still waits is withdrawn in the same
write.

Its place is read in that write, from the record it changes and the owner's word on the machine
read inside it (`model/asks/placed.py`, `criteria_kept`): in a talk it waits in the session and
attaches nothing, and otherwise it goes to the Inbox with the copy attached. The check of a task
that goes alone runs again there (`criteria_put.asked_of_him`): a "go alone" said since the
session's first check refuses the ask in the write, and nothing of it goes on record but its
stored file."""

from functools import partial
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from lem.app.asks import criteria_draft, placing, stored, taking
from lem.app.decisions.writing import updated
from lem.kernel import clock, files
from lem.model.asks import criteria_text, made, reading

if TYPE_CHECKING:
    from lem.app.criteria.where import Here
    from lem.model.asks.criteria_cards import Cards
    from lem.records.asks import Ask
    from lem.records.record import Record


def copy_of(ask: Ask) -> str:
    """The path of the copy of the criteria in the ask's folder."""
    return str(PurePosixPath(ask.path).with_name(criteria_draft.COPY))


def stored_ask(
    here: Here, record: Record, draft: criteria_draft.Drafted
) -> tuple[Ask, str]:
    """The task's next ask of the draft, its file and the copy stored once; and its digest."""
    number = len(record.task.asks) + 1
    parsed = reading.read(draft.markdown, str(here.sheet))
    ask = made.made(here.slug, number, parsed, draft.kind, clock.now())
    digested = stored.stored(draft.markdown, here.sheet, here.folder, ask)
    files.write_whole(here.folder / copy_of(ask), draft.copy.encode())
    return ask, digested


def written(here: Here, record: Record, raw: bytes, cards: Cards | None = None) -> Ask:
    """The criteria's ask on record with its stored file and its copy, in its place, before
    any send; the session's cards `cards` after the criteria."""
    draft = criteria_draft.drafted(here, record, raw, cards)
    wait = criteria_text.wait_of(record.task, draft.shown)
    ask, digested = stored_ask(here, record, draft)
    bound = made.bound(ask, digested, replaces=None, criteria=wait)
    return kept_in_place(here, bound)


def kept_in_place(here: Here, ask: Ask) -> Ask:
    """The criteria's ask `ask` as its write kept it in its place."""
    change = partial(placing.criteria_placing, ask=ask, copy=copy_of(ask))
    return taking.found(updated(here.workspace.state, here.slug, change), ask.id)
