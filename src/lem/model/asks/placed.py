"""An ask put on the task's record in the write that decides its place
(`docs/plans/2026-12-05-one-question-one-place.md`, task 1; `place.py`).

The place is read inside the write that records the ask, from the record it changes at that moment,
never before it. In a talk a line waits in the session, and nothing sends it (a move carries its
open questions to the Inbox in a moved ask of their own, `moved.py`, and while that one waits the
talk puts no new ask, `moved_line.py`); a page of a talk goes to the Inbox, marked as a talk's page
(`Ask.at_mac`), and so does every ask of a task that is no talk; its send follows the write. A
task that runs without the owner, a night's too, puts no ask: the place refuses it before the write
and in it (`place.placed`).

An ordinary ask goes with no explainer, or with the one it names, and the write refuses one that
names a page whose file is not there; the criteria's ask, which asks the owner's approval, is
refused also when its page names none (`explaining.py`).

The criteria's ask is refused in its write for every such task
(`model/criteria/alone_approval.py`). A night's criteria keep their own approval rule
(`approvers.by_night`).
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.asks import (
    criteria_text,
    explaining,
    kept,
    mockup_end,
    moved_line,
    place,
)
from lem.model.criteria import alone_approval
from lem.model.owner import alone
from lem.records.asks import Ask
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.records.record import Record


class Placed(Frozen, frozen=True, kw_only=True):
    """The ask as the write put it on record."""

    ask: Ask


def placed(record: Record, ask: Ask, *, found: bool) -> tuple[Record, Placed]:
    """The record with `ask` kept in its place as the task stands in this write: the session
    for a line of a talk, the Inbox otherwise, with its explainer attached there, and marked as
    a talk's page (`at_mac`) for a page of a talk, and the version of the mockup it shows
    attached there too. It needs no explainer, and is refused when it names one whose file is
    not there (`found` False; `explaining.py`)."""
    task = record.task
    where = place.placed(task, ask.kind)
    ask = explaining.placed_in(ask, task.slug, where, found=found, approval=False)
    versions = mockup_end.attached(ask) if where == place.IN_INBOX else ()
    ask = replace(
        ask,
        at_mac=place.at_mac(task, ask.kind),
        attachments=(*ask.attachments, *versions),
    )
    return kept.kept(record, ask), Placed(ask=ask)


def criteria_kept(record: Record, ask: Ask, copy: str, *, found: bool) -> Record:
    """The record with the criteria's ask `ask` kept in its place as the task stands in this
    write: the session in a talk, with nothing attached, and the Inbox otherwise, with the copy
    of the criteria `copy`, the explainer and the approved version of the mockup attached;
    refused when the task runs without the owner, when the standard track's page lacks its
    explainer or names one whose file is not there (`found` False), and in a talk whose
    questions a move took to his Inbox while they wait there (`moved_line.asked_anew`)."""
    task = record.task
    refusal = alone_approval.asked_of_him(task, alone.alone(task))
    if refusal is not None:
        raise refusal
    explaining.checked(ask, task.slug, found=found, approval=True)
    if place.talk(task):
        moved_away = moved_line.asked_anew(task)
        if moved_away is not None:
            raise moved_away
        ask = replace(ask, place=place.IN_SESSION, attachments=())
    else:
        pages = (*explaining.attached(ask), *mockup_end.attached(ask))
        ask = replace(ask, place=place.IN_INBOX, attachments=(copy, *pages))
    return criteria_text.kept_with(record, ask)
