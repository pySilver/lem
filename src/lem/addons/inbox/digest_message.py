"""The weekly digest as one Inbox message: its subject names the repository, the machine and the
week, its text holds one line for each task that merged (`merged_lines.py`) and, last, the line
of the tasks that waited on a question of the owner's after his yes (`waited.py`), that line
alone in a week with no merge, and its idempotency key is the repository's and the Monday's, so a
send again after a lost reply, or after a restart before the week was marked done, gets the
first message back (`plannotator inbox --help`, `idempotency_key`).

48 merges make 48 lines of about 200 characters each, about 10 KB (an unmeasured estimate, the
plan of 2026-12-05, "How it holds the load"), under the 16 KB that `read_thread` shows whole.
"""

from hashlib import sha256
from typing import TYPE_CHECKING

import httpx

from lem.addons.inbox import client, door, effects, merged_lines, waited
from lem.addons.inbox.messages import Payload
from lem.kernel import clock

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.inbox.messages import Sent
    from lem.addons.inbox.week import Window
    from lem.records.record import Record

# The characters of the checkout's hash in the key: one repository's apart from another's.
NAMED = 12
type Records = tuple[Record, ...]


def key_of(checkout: Path, window: Window) -> str:
    """The idempotency key of the repository's digest of the week of `window`."""
    named = sha256(str(checkout).encode()).hexdigest()[:NAMED]
    monday = window.monday.isoformat()
    return f"lem-digest-{named}-{monday}"


def subject_of(checkout: Path, host: str, window: Window, count: int) -> str:
    """One line that names the repository, the machine, the week and how many tasks merged."""
    tasks = {0: "no task", 1: "1 task"}.get(count, f"{count} tasks")
    monday = window.monday.isoformat()
    return (
        f"{checkout.name} on {host}: {tasks} merged in the week before Monday {monday}"
    )


def head_of(checkout: Path, host: str, window: Window) -> str:
    """The digest's first paragraph: what its lines of the merges hold."""
    since = clock.minute(window.after)
    until = clock.minute(window.until)
    return (
        f"What merged in {checkout.name} on {host} from {since} to {until}, as Lem recorded "
        "each merge: the pull request, who merged it and through what, and what the merge "
        "agent's read said."
    )


def body_of(head: str, merged: Records, waits: waited.Waits) -> str:
    """The digest's text: the head and a line for each merge, then the line of the waits past
    the owner's yes; that line alone in a week with no merge."""
    line = waited.line_of(waits)
    if not merged:
        return line
    lines = "\n".join(map(merged_lines.line_of, merged))
    return f"{head}\n\n{lines}\n\n{line}"


def payload_of(
    checkout: Path, host: str, window: Window, records: Records
) -> Payload | None:
    """The digest of `window`, of the tasks of `records` that merged in it and of the waits
    past the owner's yes whose end Lem learned in it; None when it holds neither."""
    merged = merged_lines.merged_in(records, window)
    waits = waited.waits_in(records, window)
    if not merged and not waits:
        return None
    monday = window.monday.isoformat()
    return Payload(
        body=body_of(head_of(checkout, host, window), merged, waits),
        idempotency_key=key_of(checkout, window),
        project_path=str(checkout),
        thread=f"weekly-digest-{monday}",
        subject=subject_of(checkout, host, window, len(merged)),
    )


def sent_of(
    checkout: Path, payload: Payload, transport: httpx.BaseTransport | None
) -> Sent:
    """The Inbox's receipt of the digest, sent as the board server, by no session, within one
    look's time (`door.SECONDS`)."""
    with httpx.Client(
        transport=transport, timeout=door.SECONDS, trust_env=False
    ) as http:
        service = client.Inbox(
            opened=door.status(), cwd=checkout, http=http, until=effects.deadline()
        )
        return service.send(payload, None)
