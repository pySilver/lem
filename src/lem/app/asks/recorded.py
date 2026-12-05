"""The write of an ask before its send: its file stored once in the task's folder with its
pictures, and the ask on record with its digest, its idempotency key and its place, one ask at a
time for the task, so two asks never take one id (`docs/plans/2026-12-04-questions-on-
plannotator.md`, "Who sends").

The place is read in that write, from the record it changes and the owner's word on the machine
read inside it (`model/asks/placed.py`): an ask of a talk waits in the session, and any other in
the Inbox; one that a "go alone" or a sweep of "busy" said since the session's first check
reaches goes on record already taken for the owner."""

from dataclasses import dataclass
from functools import partial
from typing import TYPE_CHECKING

from lem.app.asks import checked, placing, stored
from lem.app.decisions.writing import committed
from lem.app.tasks import release
from lem.kernel import clock, locks
from lem.model.asks import kind, made
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.asks import Ask
    from lem.records.record import Record

LOCK = "ask.lock"


@dataclass(frozen=True, kw_only=True, slots=True)
class Asked:
    """What `lem ask put` asks: the session's file, the old card question it asks again, and
    the Claude Code id of the session's shell."""

    path: Path
    replaces: str | None = None
    claude: str | None = None


def ask_of(record: Record, asked: Asked, text: str) -> Ask:
    """The task's next ask, of the checked file `text`, written now."""
    parsed = checked.checked(record, asked.path, text, asked.replaces)
    number = len(record.task.asks) + 1
    slug = record.task.slug
    return made.made(slug, number, parsed, kind.kind_of(parsed), clock.now())


def written(state: Path, slug: str, asked: Asked, text: str) -> placing.Placed:
    """The ask on record with its stored file, its digest, its idempotency key and its place,
    before any send; taken for the owner when the task goes alone in that write."""
    folder = places.task_folder(state, slug)
    with locks.held(folder / LOCK):
        ask = ask_of(release.checked(state, slug), asked, text)
        digest = stored.stored(text, asked.path, folder, ask)
        ask = made.bound(ask, digest, replaces=asked.replaces, criteria=None)
        make = partial(placing.placing, ask=ask)
        return committed(state, slug, make)[1]
