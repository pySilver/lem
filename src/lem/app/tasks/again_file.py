"""The start again's own file, `again.json` in the old task's folder (`records/again.py`): read
whole, and written whole with each ask or the intent beside what it held.

A file that does not read is a refusal, never a start again from nothing: it may hold the intent
of a start again cut off halfway, whose word a new run would ask the owner for again.
"""

from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from lem.kernel import files
from lem.kernel.errors import Refusal
from lem.records.again import Again, Asked, Intent
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.base import Moment

NAME = "again.json"


def path_of(where: places.Workspace, slug: str) -> Path:
    """The file of the task `slug`."""
    return places.task_folder(where.state, slug) / NAME


def read(where: places.Workspace, slug: str) -> Again:
    """What the file holds; nothing when it is not there."""
    return read_in(where.state, slug)


def read_in(state: Path, slug: str) -> Again:
    """What the file of the task `slug` in the state folder `state` holds; nothing when it
    is not there."""
    path = places.task_folder(state, slug) / NAME
    if not path.is_file():
        return Again()
    try:
        return msgspec.json.decode(path.read_bytes(), type=Again)
    except (OSError, msgspec.DecodeError) as error:
        raise Refusal(
            "again-unread",
            f"{path} does not read ({error}): it may hold a start again of {slug} that ran "
            "halfway, so nothing was done",
            f"put {path} right or remove it, then run lem task again {slug} again",
        ) from error


def questions(state: Path, slug: str) -> frozenset[str]:
    """The message of each question of the start again of the task `slug` in the state folder
    `state`, which the readers of the task's thread for other questions skip the answers to;
    none when the file is not there."""
    found = read_in(state, slug)
    return frozenset(ask.message_id for ask in found.asks if ask.message_id)


def written(where: places.Workspace, slug: str, again: Again) -> Again:
    """Write the file whole."""
    body = msgspec.json.format(msgspec.json.encode(again), indent=2)
    files.write_whole(path_of(where, slug), b"".join((body, b"\n")))
    return again


def asked(where: places.Workspace, slug: str, ask: Asked) -> Again:
    """The file with one more ask of the start again."""
    found = read(where, slug)
    return written(where, slug, replace(found, asks=(*found.asks, ask)))


def spent(where: places.Workspace, slug: str, now: Moment) -> None:
    """Spend the owner's word after a refusal: a new ask at `now`, with no question, so that
    only a word of his after it proves the next run."""
    asked(where, slug, Asked(at=now))


def intended(where: places.Workspace, slug: str, intent: Intent) -> Intent:
    """The file with the intent of the start again."""
    found = read(where, slug)
    written(where, slug, replace(found, intent=intent))
    return intent


def learned(where: places.Workspace, slug: str) -> None:
    """The file with the mark that the start again wrote `learned.md`."""
    found = read(where, slug)
    written(where, slug, replace(found, learned=True))


def pending(where: places.Workspace, slug: str) -> Intent | None:
    """The intent of a start again of the task `slug` that has not run to its end; None with
    no intent, or once it is done."""
    found = read(where, slug)
    return None if found.done else found.intent


def ended(where: places.Workspace, slug: str) -> None:
    """The file with the mark that the start again ran to its end."""
    found = read(where, slug)
    written(where, slug, replace(found, done=True))
