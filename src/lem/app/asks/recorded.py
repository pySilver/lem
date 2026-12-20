"""The write of an ask before its send: its file stored once in the task's folder with its
pictures, and the ask on record with its digest, its idempotency key and its place, one ask at
a time for the task, so two asks never take one id.

The place is read in that write, from the record it changes (`model/asks/placed.py`): a line of
a talk waits in the session, and any other ask, a talk's page too, in the Inbox. An ask that
names an explainer is a page (`model/asks/kind.py`, `asked_kind`), and its stored file holds
the explainer's line under its title with the link of the place the same rule gives
(`explained.py`, `ask_shown`). The words of each part of the ask are counted on that text, with
each chart out of its fold as `stored.py` writes it, before anything is written (`checked.py`,
`within`).
"""

from dataclasses import dataclass
from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.asks import (
    checked,
    explained,
    explainer_checks,
    placing,
    setting_group,
    stored,
)
from lem.app.decisions.writing import committed
from lem.app.tasks import release
from lem.kernel import clock, locks
from lem.model.asks import kind, made
from lem.model.asks.fold_charts import lifted
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator_messages import Replies
    from lem.records.asks import Ask
    from lem.records.record import Record

LOCK = "ask.lock"


@dataclass(frozen=True, kw_only=True, slots=True)
class Asked:
    """What `lem ask put` asks: the session's file, the old card question it asks again, the
    name of the session its shell gives (`app/sessions/identity.py`), the explainer page it
    names, and the version of the mockup it shows (`Ask.mockup`), none for any other ask."""

    path: Path
    replaces: str | None = None
    claude: str | None = None
    explainer: explained.Named = explained.NONE
    mockup: str | None = None


def ask_of(record: Record, asked: Asked, text: str) -> Ask:
    """The task's next ask, of the checked file `text`, written now, with the explainer it
    names, which makes it a page, and the version of the mockup it shows."""
    parsed = checked.checked(record, asked.path, text, asked.replaces)
    number = len(record.task.asks) + 1
    slug = record.task.slug
    ask_kind = kind.asked_kind(parsed, explainer=asked.explainer.name)
    ask = made.made(slug, number, parsed, ask_kind, clock.now())
    return replace(explained.on(ask, asked.explainer), mockup=asked.mockup)


def stored_of(task: tuple[Record, Path], asked: Asked, ask: Ask, text: str) -> str:
    """The ask `text` stored in the task's folder, with the line of its explainer, once the
    words of each part of it, counted on the text as it is stored, are within their limits;
    the digest of the stored text. `task` is the task's record and its folder."""
    record, folder = task
    shown = explained.ask_shown(text, record, ask, folder, asked.explainer)
    checked.within(asked.path, lifted(shown))
    return stored.stored(shown, asked.path, folder, ask)


def written(
    state: Path, slug: str, asked: Asked, text: str, inbox: Replies
) -> placing.Placed:
    """The ask on record with its stored file, its digest, its idempotency key and its place,
    before any send. A part of the ask over its words, counted on the text as it is stored, is
    refused before any write; a write that refuses it for its explainer leaves no stored
    file."""
    folder = places.task_folder(state, slug)
    with locks.held(folder / LOCK):
        record = release.checked(state, slug)
        ask = ask_of(record, asked, text)
        setting_group.checked(record.task, ask, inbox)
        digest = stored_of((record, folder), asked, ask, text)
        ask = made.bound(ask, digest, replaces=asked.replaces, criteria=None)
        make = partial(
            placing.placing, ask=ask, found=explained.found(folder, ask.explainer)
        )
        with explainer_checks.kept_or_removed(folder, ask):
            return committed(state, slug, make)[1]
