"""An ask put on the task's record in the write that decides its place
(`docs/plans/2026-12-05-one-question-one-place.md`, task 1; `place.py`).

The place is read inside the write that records the ask, from the record it changes and the
owner's word on the machine at that moment, never before it: a "go alone" or a sweep of "busy"
that ran between the session's first check and the write leaves no open ask of a talk, and one
that runs after the write finds the ask on record and takes it. In a talk the ask waits in the
session, and nothing sends it; otherwise in the Inbox, where its send follows the write. When the
task goes alone by the owner's word on it or his "busy" in that write, the ask goes on record
already taken, in the same write: each question withdrawn with its recommended option as a
decision of Lem's, or left for the session's own guess when it has none
(`alone_picks.taken_from`), and the owner's merge mark when the task has none. Such an ask is
kept as the session's, since nothing may send it.

A page placed in the session or the Inbox carries its explainer, and the write refuses one that
lacks it (`explaining.py`); an ask taken for the owner is not checked.

The criteria's ask is no question Lem takes: in a task that goes alone and whose criteria wait
for no yes of his it is refused in its write (`model/criteria/alone_approval.py`), and under
"busy" the criteria of a request somebody else wrote go to his Inbox.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import alone_picks, criteria_text, explaining, kept, place
from lem.model.criteria import alone_approval
from lem.model.owner import alone
from lem.model.task import merge_mark
from lem.records.asks import Ask
from lem.records.base import Frozen

if TYPE_CHECKING:
    from datetime import datetime

    from lem.records.busy import Busy
    from lem.records.record import Record

# The withdrawal's words of a question Lem took in the write, by the owner's word on the task or
# his "busy", as the word itself writes them (`model/task/alone_word.py`).
BY_WORD = ("you said go alone", "alone")
BY_BUSY = ("you are busy", "busy")


class Placed(Frozen, frozen=True, kw_only=True):
    """The ask as the write put it on record, and the questions Lem took for the owner in the
    same write, none when it was not taken."""

    ask: Ask
    picks: tuple[alone_picks.Pick, ...] = ()
    taken: bool = False


def of_id(record: Record, ask_id: str) -> Ask:
    """The ask `ask_id` as the record holds it."""
    return next(one for one in record.task.asks if one.id == ask_id)


def words_of(record: Record, busy: Busy | None) -> tuple[str, str]:
    """The withdrawal's words of a question Lem takes in this write: by the owner's "busy", or
    by his word on the task."""
    by = alone.alone(record.task, busy).by
    return BY_BUSY if by == BY_BUSY[1] else BY_WORD


def taken(
    record: Record, ask: Ask, busy: Busy | None, now: datetime
) -> tuple[Record, Placed]:
    """The record with `ask` on record already taken for the owner, and its picks."""
    ask = replace(ask, place=place.IN_SESSION)
    why = words_of(record, busy)
    record, picks = alone_picks.taken_from(record, ask, why, now)
    took = Placed(ask=of_id(record, ask.id), picks=picks, taken=True)
    return merge_mark.acted(record, busy, now), took


def placed(
    record: Record, ask: Ask, busy: Busy | None, now: datetime, *, found: bool
) -> tuple[Record, Placed]:
    """The record with `ask` kept in its place as the task stands in this write, with the
    owner's word `busy` on the machine: the session in a talk, the Inbox otherwise, with its
    explainer attached there; taken for the owner when the task goes alone by his word on it or
    his "busy". Refused in the session or the Inbox when it lacks its explainer, or names one
    whose file is not there (`found` False; `explaining.py`)."""
    where = place.placed(record.task, busy)
    if where == "alone":
        return taken(record, ask, busy, now)
    explaining.checked(ask, record.task.slug, found=found)
    attached = explaining.attached(ask) if where == place.IN_INBOX else ()
    ask = replace(ask, place=where, attachments=attached)
    return kept.kept(record, ask), Placed(ask=ask)


def criteria_kept(
    record: Record, ask: Ask, busy: Busy | None, copy: str, *, found: bool
) -> Record:
    """The record with the criteria's ask `ask` kept in its place as the task stands in this
    write, with the owner's word `busy` on the machine: the session in a talk, with nothing
    attached, and the Inbox otherwise, with the copy of the criteria `copy` and the explainer
    attached; refused when the task goes alone now and its criteria wait for no yes of the
    owner's, and when the standard track's page lacks its explainer or names one whose file is
    not there (`found` False)."""
    task = record.task
    refusal = alone_approval.asked_of_him(task, alone.alone(task, busy))
    if refusal is not None:
        raise refusal
    explaining.checked(ask, task.slug, found=found)
    if place.talk(task, busy):
        ask = replace(ask, place=place.IN_SESSION, attachments=())
    else:
        attached = (copy, *explaining.attached(ask))
        ask = replace(ask, place=place.IN_INBOX, attachments=attached)
    return criteria_text.kept_with(record, ask)
