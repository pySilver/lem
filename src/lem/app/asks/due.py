"""The run of the effects an answer owes, which the task's record keeps while they are due
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "One answer, wherever it comes from").

Each effect runs, and each that ran is taken out of its ask in a write of its own. One that fails
(the Inbox stopped between the answer and its withdrawal) stays due, and its failure is said; the
next `lem ask took`, `lem ask show`, `lem criteria approve` or `change --typed` with a question, or
the look of Lem's board server at a task with no live session, or at a task whose session lives
once a move took its questions to the Inbox (`addons/inbox/moves.py`), runs it again, with the
same idempotency key and the same words, so a second withdrawal changes nothing. A task with
nothing due makes no call.

Plannotator 0.29.42 refuses the withdrawal of a question the owner picked and did not send, and
gives the id `MESSAGE/KEY@N` that replaces it on purpose (`model/asks/unsent_picks.py`). Every
question a task withdraws has ended in its record, so the withdrawal goes once more as that
replace: the same words, its refs in `supersedes`, and the key of the first send and a short
digest of those refs (`docs/plans/2026-12-18-unsent-pick-blocks-withdrawal.md`, task 2). A
withdrawal that names a whole message (an ask whose keys Lem could not bind, `owed.supersedes_of`)
is replaced only when no question of its ask waits in the record (decision 9), and its replace
names each other open question of that message too. The replace is written into the `Due` before
its send, so a run after a lost receipt sends it again under its key and Plannotator gives the
first message back. When his pick moved the question's revision before the replace went,
Plannotator refuses it "since you asked", and the `Due` goes back to its first refs and key, so
the next run gets a fresh refusal with the new revision, or goes through (decision 11). Any other
refusal stays due, as before.
"""

from functools import partial
from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from lem.app.decisions.writing import updated
from lem.kernel.errors import Fault, Refusal
from lem.kernel.files import digest
from lem.model.asks import kept, owed, unsent_picks
from lem.ports.plannotator import Page
from lem.ports.plannotator_inbox import Message
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator_messages import Effects, Messages
    from lem.records.asks import Ask, Due
    from lem.records.record import Record

# Plannotator's words when a ref `@N` names a question whose revision moved since the refusal
# that gave it (0.29.42, `planSupersede`).
OUTRUN = "since you asked, so it was not replaced"
# The hex digits of a replace's digest in its key, as the server takes them
# (`addons/inbox/payload.py`, `SHORT`).
SHORT = 12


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


def run(plannotator: Effects, state: Path, slug: str, ask: Ask, due: Due) -> Due:
    """Run one effect: send the withdrawal, or stop the page; the `Due` on record that ran,
    which is the withdrawal's replace when it went as one. A talk's page in the Inbox
    (`at_mac`) is stopped by its end on record alone: its pid is its own `lem ask page`, which
    reads that end, closes its overlay and removes its mark, so no signal goes to it."""
    if due.effect == "withdraw":
        return withdrawn(plannotator, state, slug, ask, due)
    if ask.at_mac:
        return due
    page = page_of(places.task_folder(state, slug), ask, due.page)
    if page is not None:
        plannotator.stop(page)
    return due


def withdrawn(inbox: Messages, state: Path, slug: str, ask: Ask, due: Due) -> Due:
    """Send the withdrawal `due` of `ask`; the `Due` on record that went: `due`, or its replace
    on purpose after a refusal for the owner's unsent pick. A refusal that leaves nothing to
    send again is raised, and the record keeps what `again` wrote."""
    try:
        inbox.send(message_of(ask, due))
    except Refusal as error:
        found = again(state, slug, ask, due, error.why)
        if found is None:
            raise
        return withdrawn(inbox, state, slug, ask, found)
    return due


def again(state: Path, slug: str, ask: Ask, due: Due, why: str) -> Due | None:
    """The `Due` to send in place of `due` after Plannotator's refusal `why`, written into the
    record before its send: its replace on purpose. None for any other refusal: a replace
    refused "since you asked" first goes back to its first refs and key in the record."""
    outrun = replaced(due) and OUTRUN in why
    found = None if outrun else replace_of(ask, due, why)
    new = first_of(due) if outrun else found
    if new is not None:
        change = partial(swapped, ask_id=ask.id, old=due, new=new)
        updated(state, slug, change)
    return found


def replace_of(ask: Ask, due: Due, why: str) -> Due | None:
    """`due` as its replace on purpose after Plannotator's refusal `why` for the owner's unsent
    pick: the refs the refusal gives in `supersedes`, under the first key and a short digest of
    those refs. None for any other refusal, for a `Due` with no key, for a whole-message `Due`
    of an ask that still has a question that waits in the record (decision 9), and for refs
    that `due` holds already, which would send the refused message again."""
    whole = any("/" not in ref for ref in due.supersedes)
    if due.idempotency_key is None or (whole and waits(ask)):
        return None
    found = unsent_picks.read(why, due.supersedes)
    if found is None or found.refs == due.supersedes:
        return None
    first = first_of(due).idempotency_key
    key = f"{first}-{short(found.refs)}"
    return replace(due, supersedes=found.refs, idempotency_key=key)


def first_of(due: Due) -> Due:
    """`due` at its first refs and key: each ref with no revision `@N`, and the key with no
    replace's digest (a hex digest, which holds no `-`); `due` itself when it is no replace."""
    if not replaced(due) or due.idempotency_key is None:
        return due
    refs = (ref.partition("@")[0] for ref in due.supersedes)
    key = due.idempotency_key.rpartition("-")[0]
    return replace(due, supersedes=tuple(dict.fromkeys(refs)), idempotency_key=key)


def replaced(due: Due) -> bool:
    """Whether `due` is a replace on purpose: a ref of it names a question at a revision."""
    return any("@" in ref for ref in due.supersedes)


def waits(ask: Ask) -> bool:
    """Whether a question of `ask` still waits in the task's record."""
    return any(one.state == "open" for one in ask.questions)


def short(refs: tuple[str, ...]) -> str:
    """The first hex digits of the sha256 of `refs` as JSON, as the server's key takes them."""
    return digest(msgspec.json.encode(refs))[:SHORT]


def swapped(record: Record, ask_id: str, old: Due, new: Due) -> Record:
    """The record with the ask `ask_id` owing `new` in place of `old`; as it was when the ask
    no longer owes `old`."""
    ask = next(one for one in record.task.asks if one.id == ask_id)
    due = tuple(new if one == old else one for one in ask.due)
    return kept.kept(record, replace(ask, due=due))


def cleared(record: Record, ask_id: str, due: Due) -> Record:
    """The record with `due` no longer owed by the ask `ask_id`."""
    ask = next(one for one in record.task.asks if one.id == ask_id)
    return kept.kept(record, owed.done(ask, due))


def ran(state: Path, slug: str, plannotator: Effects) -> tuple[str, ...]:
    """Run each effect the task's asks owe; each one that failed, as `ASK: EFFECT: WHY`, which
    stays due."""
    failed: list[str] = []
    for ask in tasks.read(state, slug).task.asks:
        for due in ask.due:
            try:
                went = run(plannotator, state, slug, ask, due)
            except (Refusal, Fault) as error:
                failed.append(f"{ask.id}: {due.effect}: {error}")
                continue
            updated(state, slug, partial(cleared, ask_id=ask.id, due=went))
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
            went = withdrawn(inbox, state, slug, ask, due)
        except (Refusal, Fault) as error:
            failed.append(f"{ask.id}: {due.effect}: {error}")
            continue
        updated(state, slug, partial(cleared, ask_id=ask.id, due=went))
    return tuple(failed)
