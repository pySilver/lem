"""The run of the effects an answer owes, which the task's record keeps while they are due
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "One answer, wherever it comes from").

Each effect runs, and each that ran is taken out of its ask in a write of its own. One that fails
(the Inbox stopped between the answer and its withdrawal) stays due, and its failure is said; the
next `lem ask took`, `lem ask show`, `lem criteria approve` or `change --typed` with a question, or
the look of Lem's board server at a task with no live session, or at a task whose session lives
once a move took its questions to the Inbox (`addons/inbox/moves.py`), runs it again, with the
same idempotency key and the same words, so a second withdrawal changes nothing. A task with
nothing due makes no call.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.decisions.writing import updated
from lem.kernel.errors import Fault, Refusal
from lem.model.asks import kept, owed
from lem.ports.plannotator import Page
from lem.ports.plannotator_inbox import Message
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator_messages import Effects, Messages
    from lem.records.asks import Ask, Due
    from lem.records.record import Record


def message_of(ask: Ask, due: Due) -> Message:
    """The withdrawal's message: its words in the ask's thread, as a reply to the ask's
    message, with what it withdraws and its key."""
    return Message(
        thread=ask.thread,
        body=due.body or "",
        reply_to=ask.receipt.message_id if ask.receipt else None,
        supersedes=due.supersedes,
        idempotency_key=due.idempotency_key,
    )


def page_of(folder: Path, ask: Ask, number: int | None) -> Page | None:
    """The page `number` of the ask as the port stops it, or None when the ask has none."""
    page = next((one for one in ask.pages if one.number == number), None)
    if page is None:
        return None
    return Page(
        kind="annotate",
        document=str(folder / page.path),
        url=page.address,
        pid=page.pid,
    )


def run(plannotator: Effects, folder: Path, ask: Ask, due: Due) -> None:
    """Run one effect: send the withdrawal, or stop the page. A talk's page in the Inbox
    (`at_mac`) is stopped by its end on record alone: its pid is its own `lem ask page`, which
    reads that end, closes its overlay and removes its mark, so no signal goes to it."""
    if due.effect == "withdraw":
        plannotator.send(message_of(ask, due))
        return
    if ask.at_mac:
        return
    page = page_of(folder, ask, due.page)
    if page is not None:
        plannotator.stop(page)


def cleared(record: Record, ask_id: str, due: Due) -> Record:
    """The record with `due` no longer owed by the ask `ask_id`."""
    ask = next(one for one in record.task.asks if one.id == ask_id)
    return kept.kept(record, owed.done(ask, due))


def ran(state: Path, slug: str, plannotator: Effects) -> tuple[str, ...]:
    """Run each effect the task's asks owe; each one that failed, as `ASK: EFFECT: WHY`, which
    stays due."""
    folder = places.task_folder(state, slug)
    failed: list[str] = []
    for ask in tasks.read(state, slug).task.asks:
        for due in ask.due:
            try:
                run(plannotator, folder, ask, due)
            except (Refusal, Fault) as error:
                failed.append(f"{ask.id}: {due.effect}: {error}")
                continue
            updated(state, slug, partial(cleared, ask_id=ask.id, due=due))
    return tuple(failed)


def withdrew(state: Path, slug: str, inbox: Messages, ask_id: str) -> tuple[str, ...]:
    """Run each withdrawal the ask `ask_id` owes, as the command that wrote its receipt does
    for a withdrawal decided while its send was under way (`model/asks/held.py`); each one
    that failed, as `ran` gives it, which stays due for the next run."""
    record = tasks.read(state, slug)
    ask = next(one for one in record.task.asks if one.id == ask_id)
    failed: list[str] = []
    for due in ask.due:
        if due.effect != "withdraw":
            continue
        try:
            inbox.send(message_of(ask, due))
        except (Refusal, Fault) as error:
            failed.append(f"{ask.id}: {due.effect}: {error}")
            continue
        updated(state, slug, partial(cleared, ask_id=ask.id, due=due))
    return tuple(failed)
