"""A reply of the owner's kept on its task's record as a word taken (`Task.heard`), so that no take
runs it again (`heard.py`)."""

from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.decisions.writing import updated

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record


def kept(record: Record, *, reply: str) -> Record:
    """The record with the reply `reply` taken as the owner's word."""
    heard = tuple(dict.fromkeys((*record.task.heard, reply)))
    return replace(record, task=replace(record.task, heard=heard))


def keep(state: Path, slug: str, reply: str) -> None:
    """Keep the reply `reply` on the record of the task `slug` as a word taken."""
    updated(state, slug, partial(kept, reply=reply))
