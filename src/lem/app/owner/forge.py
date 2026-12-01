"""The board server's last look at the forge, `forge.json` in the state folder, as the list of
what waits reads it (`board_model.forge_look` and `conflicts` on `main`).

The server's forge duty writes it; this is its form: when it looked, and for each task with an
open pull request the head the forge saw, whether the forge can merge it, and when the look that
saw it ran, which starts the clock of a missed look (`forge_open.py`); and the time and the
forge's own words of the last look that failed, which a later good look and a tick with no pull
request open leave as they are, so a failure stays on record after a restart. The forge calls a
request conflicting only at the head Lem proposed last, so a head the task moved since counts for
nothing. No file is no look yet.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.records.base import Frozen, Moment, Sha, Slug

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

    from lem.records.record import Record

LOOK = "forge.json"
CONFLICTING = "CONFLICTING"


class Seen(Frozen, frozen=True, kw_only=True):
    """What the forge said of one task's pull request: its head, GitHub's `mergeable`, and when
    the look that saw it ran (none in a `forge.json` of Lem 0.4.4)."""

    head: Sha
    mergeable: str | None = None
    looked: Moment | None = None


class Look(Frozen, frozen=True, kw_only=True):
    """The server's last good look at the forge, the last look that failed (its time and the
    forge's words; none in a `forge.json` of Lem 0.4.4), or why the file could not be read."""

    looked: Moment | None = None
    seen: dict[Slug, Seen] = msgspec.field(default_factory=dict)
    said: str | None = None
    failed: Moment | None = None
    failure: str | None = None


def read(state: Path) -> Look:
    """The last look; a damaged cache gives no forge facts and says why."""
    path = state / LOOK
    try:
        return msgspec.json.decode(path.read_bytes(), type=Look)
    except FileNotFoundError:
        return Look()
    except (OSError, msgspec.DecodeError) as error:
        return Look(said=f"Lem could not read the forge facts in {path}: {error}")


def seen_of(look: Look, slugs: Iterable[str]) -> dict[str, Seen]:
    """What `look` saw of each task of `slugs` that it saw."""
    seen = look.seen
    return {slug: seen[slug] for slug in slugs if slug in seen}


def conflicts(look: Look, record: Record) -> bool:
    """Whether the forge calls the task's pull request conflicting at the head Lem proposed."""
    seen = look.seen.get(record.task.slug)
    proposed = record.landing.proposed if record.landing else None
    if seen is None or proposed is None:
        return False
    return seen.mergeable == CONFLICTING and seen.head == proposed.tip
