"""The move of a talk's open questions in the session (its lines and its criteria; a talk's page
waits in the Inbox already) to the task's thread in the owner's Inbox while he is away from the
Mac: one moved ask for the task, kept on record before its send, settled by its receipt
(`model/asks/moved.py`; `docs/plans/2026-12-10-away-from-the-mac-moves-the-talk.md`, task 2, and
its decision "A move is a moved ask").

A move is two writes of the task's record, each under the task's lock, with the send between
them. The freeze (`frozen`) writes the moved ask's text once into the task's folder, as `lem ask
put` stores an ask, with its digest and its own idempotency key, under the task's lock of asks, so
that no ask of the session takes its id; it attaches each explainer of the asks it carries, with
the approved version of the mockup beside it (`Ask.mockup`), and, when it carries the criteria's
question, the copy of the criteria, and is bound to the criteria's wait. It changes nothing else.
The send (`sent`) sends that stored text with that key, as Lem's server, and its receipt's write
moves the questions (`model/asks/moved_receipt.py`); so does every later send of it, by the
server, by `lem ask show`, or again after a failure, so a send whose receipt was lost returns the
first message. A task with a moved ask that still waits gets no
second one.

A moved ask the Inbox has not taken is withdrawn unsent (`withdrawn_unsent`) when no question it
carries still waits, or when the owner is back at the Mac: its questions never left the session.
"""

from functools import partial
from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.asks import criteria_draft, recorded, send, stored
from lem.app.decisions.writing import updated
from lem.kernel import clock, locks
from lem.kernel.errors import Refusal
from lem.model.asks import (
    explaining,
    kept,
    made,
    mockup_end,
    moved,
    moved_made,
    moved_text,
    moved_unsent,
)
from lem.model.task import explainer_address, explainers
from lem.store import places, tasks

if TYPE_CHECKING:
    from lem.ports.plannotator_messages import Messages
    from lem.records.asks import Ask
    from lem.records.base import Moment
    from lem.records.record import Record
    from lem.records.task import Task

# The task's state folder and its slug.
type Where = tuple[Path, str]


def explainer_line(folder: Path, ask: Ask, space: str | None) -> str:
    """The line of the explainer of `ask` as the Inbox shows it: the board's address on the
    owner's tailnet under the workspace's address `space`, or the page's path alone."""
    name = ask.explainer or ""
    path = str(folder / explainers.relative(name))
    link = explainer_address.within(space, ask.thread, name) if space else None
    return explaining.line_of(name, path, link)


def part_of(folder: Path, ask: Ask, numbers: frozenset[int], space: str | None) -> str:
    """The part of the moved ask's text of the ask `ask` it carries: its stored text with only
    the blocks of its questions `numbers`, its explainer's line for the Inbox, and its first
    heading one level down."""
    text = (folder / ask.path).read_text(encoding="utf-8")
    shown = moved_text.without_closed(text, ask.path, numbers)
    if ask.explainer is not None:
        shown = moved_text.explainer_moved(shown, explainer_line(folder, ask, space))
    return moved_text.demoted(shown)


def text_of(folder: Path, task: Task, space: str | None) -> str:
    """The moved ask's text of the open questions of the session of `task`."""
    parts = [
        part_of(folder, ask, moved_made.numbers_of(task, ask), space)
        for ask in moved_made.carried_asks(task)
    ]
    hold = moved.held(task)
    if hold is not None:
        parts.append(moved_text.hold_part(task.slug, hold))
    return moved_text.composed(task.slug, tuple(parts))


def attachments_of(asks: tuple[Ask, ...]) -> tuple[str, ...]:
    """The files the moved ask attaches: the explainer of each ask it carries, the version of
    the mockup it shows after it, and the copy of the criteria of a criteria's ask it
    carries."""
    copies = (
        str(PurePosixPath(ask.path).with_name(criteria_draft.COPY))
        for ask in asks
        if ask.criteria is not None
    )
    pages = (
        path
        for ask in asks
        for path in (*explaining.attached(ask), *mockup_end.attached(ask))
    )
    return tuple(dict.fromkeys((*pages, *copies)))


def keeping(record: Record, ask: Ask) -> Record:
    """The record with the moved ask `ask` kept, unless a moved ask of the task already waits
    in it, which leaves it as it is."""
    if moved.waiting(record.task) is not None:
        return record
    return kept.kept(record, ask)


def checked(task: Task) -> None:
    """Refuse a move whose questions a move before it carried, when the Inbox read that one's
    questions otherwise than Lem: the same text would fail the same way."""
    keys = tuple(one.key for one in moved.carried(task))
    found = moved_unsent.failed(task, keys)
    if found is None:
        return
    raise Refusal(
        "ask-keys",
        f"the move of the ask {found.id} of {task.slug} reached the owner's Inbox, which read "
        "its questions otherwise than Lem, so it moved nothing; the same questions would fail "
        "the same way",
        "the questions stay in the session, and the owner answers them there",
    )


def stored_and_kept(where: Where, text: str, ask: Ask) -> Ask | None:
    """Store the moved ask's `text` once in the task's folder, and keep the ask on record with
    its digest; the moved ask that waits after that write, whose stored file is the only one
    left."""
    folder = places.task_folder(*where)
    digest = stored.stored(text, folder / ask.path, folder, ask)
    bound = replace(ask, digest=digest)
    saved = updated(*where, partial(keeping, ask=bound))
    found = moved.waiting(saved.task)
    if found is None or found.id != ask.id:
        stored.removed(folder, ask)
    return found


def frozen(where: Where, now: Moment, space: str | None = None) -> Ask | None:
    """The task's moved ask that waits, or one frozen now of the open questions of its session,
    on record with its stored text before any send; None when no question waits in the
    session. `space` is the workspace's address on the owner's tailnet, which the link of an
    explainer names, None while no such address is known (the page's path stands alone). The
    moved ask's moment is Lem's clock after the read of the task, never before `now`: a hold
    the read found was put before it, so its receipt knows the hold it carries
    (`moved.hold_carried`), whatever time the board server's pass took before this task."""
    folder = places.task_folder(*where)
    with locks.held(folder / recorded.LOCK):
        task = tasks.read(*where).task
        found = moved.waiting(task)
        if found is not None or not moved.carried(task):
            return found
        checked(task)
        text = text_of(folder, task, space)
        at = max(now, clock.now())
        return stored_and_kept(
            where,
            text,
            moved_made.made_of(
                task, text, at, attachments_of(moved_made.carried_asks(task))
            ),
        )


def sent(
    inbox: Messages, where: Where, now: Moment, space: str | None = None
) -> Ask | None:
    """The task's moved ask, frozen when it has none, sent as Lem's server with its key when
    the Inbox has not taken it, and its receipt written, which moves its questions; None when
    no question waits in the session. A send the Inbox refuses is raised, with the moved ask on
    record and every question where it was."""
    ask = frozen(where, now, space)
    if ask is None or ask.receipt is not None:
        return ask
    return send.sent(inbox, where, ask, made.SERVER, now)


def withdrawn_unsent(where: Where, now: Moment, *, back: bool) -> Record:
    """The task's record after its moved ask that the Inbox has not taken is withdrawn unsent,
    when the owner is `back` at the Mac or no question it carries still waits
    (`moved_unsent.withdrawn_unsent`)."""
    state, slug = where
    return updated(
        state, slug, partial(moved_unsent.withdrawn_unsent, now=now, back=back)
    )
