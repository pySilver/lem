"""A reply of the owner's kept on its task's record as a word taken (`Task.heard`), so that no take
runs it again (`heard.py`), and the keep of a "busy" or "back" that a newer one outranks.

"busy" and "back" set one state of the machine, so of those that one look of Lem's board server
reads in every workspace, only the newest runs: each older one is kept here with the line `NEWER`
and runs nothing (`docs/plans/2026-12-06-his-inbox-words-always-answered.md`, task 1 and decision
2).
"""

from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.asks import inbox_heard
from lem.app.decisions.writing import updated
from lem.kernel import clock

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

# The line of a "busy" or "back" that a newer one, read at the same look, outranks.
NEWER = "A newer {newer} of the owner's, of {at}, came after it, and this {word} changes nothing."


def kept(record: Record, *, reply: str) -> Record:
    """The record with the reply `reply` taken as the owner's word."""
    heard = tuple(dict.fromkeys((*record.task.heard, reply)))
    return replace(record, task=replace(record.task, heard=heard))


def keep(state: Path, slug: str, reply: str) -> None:
    """Keep the reply `reply` on the record of the task `slug` as a word taken."""
    updated(state, slug, partial(kept, reply=reply))


def passed(
    state: Path, slug: str, heard: inbox_heard.Heard, newer: inbox_heard.Heard
) -> inbox_heard.WordTaken:
    """Keep the reply of a "busy" or "back" that the `newer` one, read at the same look,
    outranks, and run nothing."""
    keep(state, slug, heard.reply)
    at = clock.minute(newer.at)
    said = NEWER.format(newer=newer.word, at=at, word=heard.word)
    return inbox_heard.WordTaken(
        reply=heard.reply, word=heard.word, said=said, took=True
    )
