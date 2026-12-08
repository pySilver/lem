"""The write of an ask before its send: its file stored once in the task's folder with its
pictures, and the ask on record with its digest, its idempotency key and its place, one ask at a
time for the task, so two asks never take one id
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "Who sends").

The place is read in that write, from the record it changes and the owner's word on the machine
read inside it (`model/asks/placed.py`): an ask of a talk waits in the session, and any other in
the Inbox; one that a "go alone" or a sweep of "busy" said since the session's first check
reaches goes on record already taken for the owner. A page placed in the session or the Inbox
carries the explainer it names, whose line its stored file holds under its title
(`explained.py`)."""

from dataclasses import dataclass
from functools import partial
from typing import TYPE_CHECKING

from lem.app.asks import checked, explained, explainer_checks, placing, stored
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
    """What `lem ask put` asks: the session's file, the old card question it asks again, the
    Claude Code id of the session's shell, and the explainer page it names."""

    path: Path
    replaces: str | None = None
    claude: str | None = None
    explainer: explained.Named = explained.NONE


def ask_of(record: Record, asked: Asked, text: str) -> Ask:
    """The task's next ask, of the checked file `text`, written now, with the explainer it
    names."""
    parsed = checked.checked(record, asked.path, text, asked.replaces)
    number = len(record.task.asks) + 1
    slug = record.task.slug
    ask_kind = kind.kind_of(parsed)
    ask = made.made(slug, number, parsed, ask_kind, clock.now())
    return explained.on(ask, asked.explainer)


def written(state: Path, slug: str, asked: Asked, text: str) -> placing.Placed:
    """The ask on record with its stored file, its digest, its idempotency key and its place,
    before any send; taken for the owner when the task goes alone in that write. A write that
    refuses it for its explainer leaves no stored file."""
    folder = places.task_folder(state, slug)
    with locks.held(folder / LOCK):
        record = release.checked(state, slug)
        ask = ask_of(record, asked, text)
        digest = stored.stored(
            explained.shown(text, record, folder, asked.explainer),
            asked.path,
            folder,
            ask,
        )
        ask = made.bound(ask, digest, replaces=asked.replaces, criteria=None)
        make = partial(
            placing.placing, ask=ask, found=explained.found(folder, ask.explainer)
        )
        with explainer_checks.kept_or_removed(folder, ask):
            return committed(state, slug, make)[1]
