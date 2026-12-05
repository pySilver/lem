"""The weekly digest of what merged, one Inbox message for each repository on each machine
(the plan of 2026-12-05, task 4; the task's decisions 6, 11, 16, 19 and 24).

The board server's look at the Inbox asks it first, before the look's early return when nothing
waits for the owner. It is due from Monday 08:00 local time while `digest.json` does not name
that Monday (`week.py`); it waits for no look at GitHub. The first look of a repository with no
`digest.json` sends nothing and marks the newest Monday done at its 08:00, so the first digest
goes on the Monday after it and covers the 7 days before. It reads the `task.json` of each task
in this checkout's state folder, so only the tasks of this machine, which the prune keeps, for its
merges and for the waits of the owner past his yes to their criteria (`waited.py`). A week with
no merge and no such wait is marked done and sends nothing; a week with a wait and no merge sends
the line of the waits alone. The step catches its own fault: the look goes on
to the merge questions, the fault is the Inbox record's problem of that look, and the server's
log has it once while it stays the same.
"""

import logging
from datetime import UTC
from typing import TYPE_CHECKING

import msgspec

from lem.addons.inbox import digest_message, digest_store, week
from lem.kernel import locks
from lem.kernel.errors import Fault, Refusal
from lem.store import guard, survey

if TYPE_CHECKING:
    import httpx

    from lem.records.record import Record
    from lem.store.places import Workspace

LOGGER = logging.getLogger(__name__)
STEP = "the weekly digest"
SAID = digest_store.Said()


def step(
    where: Workspace,
    local: week.Local,
    transport: httpx.BaseTransport | None = None,
) -> str | None:
    """Send the repository's digest when it is due: None when nothing failed, else the line of
    the fault, with the step's name. A workspace with no state folder has no task to tell."""
    if not where.state.is_dir():
        return None
    try:
        looked(where, local, transport)
    except (Fault, Refusal, OSError) as error:
        return failed(where, error)
    SAID.new(where.state, None)
    return None


def looked(
    where: Workspace, local: week.Local, transport: httpx.BaseTransport | None
) -> None:
    """Send the digest that waits for its receipt, or the one that is due, or mark the first
    look's Monday done, under the lock."""
    guard.writable(where.state)
    with locks.held(where.state / digest_store.LOCK):
        saved = digest_store.read(where.state)
        if saved.pending is not None:
            finished(where, saved.pending, transport)
            return
        if saved.at is None:
            first(where, week.first_of(local.at))
            return
        window = week.window_of(local.at, saved.at)
        if saved.monday != window.monday:
            due(where, local, window, saved, transport)


def first(where: Workspace, window: week.Window) -> None:
    """Mark the first look's Monday done at its 08:00 and send nothing: the week before it ran
    before the repository had a digest."""
    done = digest_store.Digested(monday=window.monday, at=window.until.astimezone(UTC))
    digest_store.write(where.state, done)


def due(
    where: Workspace,
    local: week.Local,
    window: week.Window,
    saved: digest_store.Digested,
    transport: httpx.BaseTransport | None,
) -> None:
    """Send the digest of `window`, kept before its send; mark a week with no merge and no
    wait past the owner's yes done."""
    built = digest_message.payload_of(
        where.checkout, local.host, window, records_of(where)
    )
    at = window.until.astimezone(UTC)
    if built is None:
        done = digest_store.Digested(monday=window.monday, at=at)
        digest_store.write(where.state, done)
        return
    pending = digest_store.Pending(monday=window.monday, at=at, payload=built)
    digest_store.write(where.state, msgspec.structs.replace(saved, pending=pending))
    finished(where, pending, transport)


def records_of(where: Workspace) -> tuple[Record, ...]:
    """Every task's record of the state folder; refused while one does not read, which could
    be a merge the digest would leave out."""
    read = survey.records(where.state)
    survey.require_complete(survey.warnings(where.state, read.unread))
    return read.readable


def finished(
    where: Workspace,
    pending: digest_store.Pending,
    transport: httpx.BaseTransport | None,
) -> None:
    """Send the kept message with its first key, then mark its Monday done."""
    sent = digest_message.sent_of(where.checkout, pending.payload, transport)
    done = digest_store.Digested(
        monday=pending.monday, at=pending.at, message=sent.message_id
    )
    digest_store.write(where.state, done)


def failed(where: Workspace, error: Exception) -> str:
    """The line of the step's fault, which the server's log gets when it is new."""
    why = error.why if isinstance(error, Refusal) else str(error)
    name = where.checkout.name
    line = f"{STEP} of {name} failed: {why}"
    if SAID.new(where.state, line):
        LOGGER.warning("lem serve: %s", line)
    return line
