"""`lem ask put SLUG --criteria`: the criteria that wait for the owner's yes, asked once as an ask
that Lem writes (`docs/plans/2026-12-04-questions-on-plannotator.md`, "The criteria answer";
criterion 2).

The decision comes first (`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`,
criterion 1): one question, "Approve the criteria of SLUG?", with, inside it, the line that says why
the request is not his own sentence, with its source, when it is not (`mode.not_his`), Lem's line
that a note naming a criterion is a No and, when they are asked again after his No, his note, and
Yes and No; the one line of the personas' read or of its skip; the task's `criteria.md` whole, as
the Inbox draws it, each line that would open a block of the Inbox changed and each change of his
marked in place; the session's cards (`--cards FILE`: one for each criterion a read of this text
doubts and each obstacle its code check's line names, which the ask requires, `criteria_parts.py`,
with that line and "Left out / taken as given"); and last his directions, the personas' own words
and the grilling in closed folds (`criteria_folds.py`). It has one place
(`model/asks/place.py`): in a talk the session alone, as one page over it for the standard track's
set and one line for the fast track's one criterion, with nothing sent, no copy attached and no
Inbox that must run; otherwise the task's thread in his Inbox, which gives every question a box
for his note, with a copy of the same criteria attached, so a note on a line comes back with that
line. The page carries the explainer the session made for it (`explained.py`): its line under the
title, and in the Inbox the page attached beside the copy; the write refuses a page without it.
When the owner approved a version of the mockup (`--mockup NAME`), the ask keeps it
(`Ask.mockup`): the one check of a version refuses it before anything is written
(`mockup_checks.py`), its page opens it after the explainer, and an ask of the Inbox attaches it
beside the explainer (`docs/plans/2026-12-14-clickable-mockup-before-the-yes.md`, task 3).
It is written before its send (`criteria_ask.py`), which reads its place in that write; sent,
when its place is the Inbox, as the session that runs the command; and each effect an older
criteria's ask owes runs after it.

In a task that runs without the owner, the ask is refused before the criteria are read or a
question is written. Its criteria take `lem criteria approve --alone`, with the approval rule
of its path (`model/criteria/approvers.py`). In a talk whose questions a move took to his Inbox,
it is refused the same way while they wait there (`model/asks/moved_line.py`).
"""

from typing import TYPE_CHECKING

from lem.app.asks import (
    criteria_ask,
    criteria_parts,
    due,
    mockup_checks,
    recorded,
    send,
)
from lem.app.asks import inbox as inboxes
from lem.app.asks.put import Put, said
from lem.app.criteria import texts, where
from lem.kernel import clock, locks
from lem.model.asks import made, moved_line, place
from lem.model.criteria import alone_approval
from lem.model.owner import alone

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator import Plannotator


def asked_of_him(here: where.Here) -> None:
    """Refuse the criteria's ask in a task that runs without the owner, and in a talk whose
    questions a move took to his Inbox while they wait there (`moved_line.asked_anew`), before
    any file is stored."""
    task = here.read().task
    refusal = alone_approval.asked_of_him(task, alone.alone(task))
    if refusal is None and place.talk(task):
        refusal = moved_line.asked_anew(task)
    if refusal is not None:
        raise refusal


def put(
    folder: Path,
    slug: str,
    claude: str | None,
    plannotator: Plannotator,
    given: criteria_ask.Given = criteria_ask.NOTHING,
) -> Put:
    """Ask the owner's yes to the criteria that wait for it, with the session's cards of
    `given` after them, its explainer and the version of the mockup he approved, in its one
    place: sent as the session when that is the Inbox, which must run then."""
    here = where.acting_of(folder, slug)
    asked_of_him(here)
    if given.mockup is not None:
        mockup_checks.checked(here.folder, slug, given.mockup)
    raw = texts.bytes_of(here.sheet, "the criteria that wait for the owner's yes")
    checked_cards = criteria_parts.checked(here, raw, given.cards)
    if not place.talk(here.read().task):
        inboxes.running(plannotator)
    with locks.held(here.folder / recorded.LOCK):
        done = criteria_ask.written(here, here.read(), raw, checked_cards, given)
    if done.place == place.IN_INBOX:
        done = send.sent(
            plannotator,
            (here.workspace.state, slug),
            done,
            made.sender_of(claude),
            clock.now(),
        )
    return Put(
        ask=done.id,
        kind=done.kind,
        thread=done.receipt.url if done.receipt else "",
        path=str(here.folder / done.path),
        say=said(slug, done),
        due=due.ran(here.workspace.state, slug, plannotator),
    )
