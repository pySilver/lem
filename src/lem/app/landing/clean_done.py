"""`lem land clean` on a task whose cleanup ran already, by its session or by the board server:
the stored result, with `done` as what comes next, so that a session that runs it after the
server's cleanup (the stage text of Lem 0.4.8 asks it) learns what went and who took it."""

from typing import TYPE_CHECKING

import msgspec

from lem.app.landing import following
from lem.kernel.envelope import Envelope
from lem.model.landing.clean_items import given
from lem.model.landing.world import Due
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path


def stored(folder: Path, slug: str) -> Envelope | None:
    """The stored result of the task's cleanup when it ran already; else None."""
    record = tasks.read(places.workspace(folder).state, slug)
    landing = record.landing
    cleaned = landing.cleaned if landing else None
    if landing is None or cleaned is None or landing.phase != "ended":
        return None
    who = "the board's server" if cleaned.by == "server" else "the task's session"
    due = Due(step="done", why=f"its cleanup ran already, taken by {who}")
    return Envelope(
        ok=True,
        outcome=msgspec.Raw(msgspec.json.encode(given(cleaned, None))),
        following=following.following(slug, due),
    )
