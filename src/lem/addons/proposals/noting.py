"""The owner's notes on the night's and the retro's told files, taken back from his Inbox into
the proposals' items, or for a refuted proposal whose item is gone into `refuted_notes.py` (the
plan of 2026-12-05, task 6; criterion 8).

Each told send with an undecided item (`notes_open.py`), but one the review thread carried, whose
notes come with the owner's picks (`review_picks.py`), is read by its thread's id, and each
reply of his in it that `notes.json` does not hold yet gives his notes on the told file
(`model/asks/file_notes.py`). The reads go before the records' lock, the writes under it
(`note_writes.py`). Each reply is read on its own: a reply in a form Lem does not read is one
problem line that names it by its id, and the other replies of its thread go on; that reply is
not taken, and is read again at the next look. A thread that does not read is one problem line,
and the other threads go on. The board server's look at the Inbox runs it
(`addons/inbox/notes.py`), and `lem proposals list` runs it first, so the retro's step 1 reads
every note sent before it. A note starts no task and drops no item.
"""

from typing import TYPE_CHECKING, Protocol

from lem.addons.proposals import notes_store
from lem.addons.proposals.note_writes import Replied, written
from lem.kernel.errors import Fault, Refusal
from lem.model.asks import file_notes
from lem.records.base import Frozen
from lem.store import reviewer_items

if TYPE_CHECKING:
    import datetime as dt
    from pathlib import Path

    from lem.addons.proposals.notes_open import Told
    from lem.ports.plannotator_threads import Thread, ThreadMessage


class Threads(Protocol):
    """A thread of the Inbox by its id, with every message."""

    def thread(self, thread_id: str) -> Thread: ...


class Imported(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """What one import did: a line for each note written into its item, a line for each note
    written nowhere with why, and a line for each told thread or reply that did not read."""

    taken: tuple[str, ...] = ()
    skipped: tuple[str, ...] = ()
    problems: tuple[str, ...] = ()


def replied_of(told: Told, reply: str, body: str) -> Replied:
    """The reply `reply` of the owner, whose text is `body`, with his notes on the told file
    of `told`."""
    notes = file_notes.notes_on(body, told.name)
    return Replied(told=told, reply=reply, notes=notes)


def new_of(
    told: Told, threads: Threads, taken: notes_store.Taken
) -> list[ThreadMessage]:
    """The owner's replies in the thread of `told` that `taken` does not hold."""
    done = taken.of(told.receipt.thread_id)
    thread = threads.thread(told.receipt.thread_id)
    his = [one for one in thread.messages if one.author.kind == "person"]
    return [one for one in his if one.id not in done]


def read_one(
    told: Told, threads: Threads, taken: notes_store.Taken
) -> tuple[list[Replied], list[str]]:
    """The owner's replies in the thread of `told` that `taken` does not hold, with his notes
    on the told file, and a line for each of them that does not read, which names it by its
    id."""
    found: list[Replied] = []
    problems: list[str] = []
    for one in new_of(told, threads, taken):
        try:
            found.append(replied_of(told, one.id, one.body))
        except Fault as fault:
            problems.append(f"the reply {one.id} in the thread of {told.name}: {fault}")
    return found, problems


def read_all(
    opened: tuple[Told, ...], threads: Threads, taken: notes_store.Taken
) -> tuple[list[Replied], list[str]]:
    """The replies of each told thread, and a line for each thread or reply that did not
    read."""
    found: list[Replied] = []
    problems: list[str] = []
    for told in opened:
        try:
            replies, unread = read_one(told, threads, taken)
        except Refusal as refusal:
            problems.append(f"the thread of {told.name}: {refusal.why}")
        except Fault as fault:
            problems.append(f"the thread of {told.name}: {fault}")
        else:
            found.extend(replies)
            problems.extend(unread)
    return found, problems


def imported(
    state: Path, opened: tuple[Told, ...], threads: Threads, today: dt.date
) -> Imported:
    """Take the owner's notes of the told threads `opened` of the state folder `state` into
    their items, as notes taken on `today`."""
    if not opened:
        return Imported()
    found, problems = read_all(opened, threads, notes_store.read(state))
    with reviewer_items.held(state):
        taken, skipped = written(state, found, today)
    return Imported(taken=taken, skipped=skipped, problems=tuple(problems))
