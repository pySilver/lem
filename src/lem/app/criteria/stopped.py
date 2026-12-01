"""A change of the criteria that stopped between its record and its file: the record asks his
yes to the new text, and `criteria.md` still holds the text before (`kept_before` on `main`).
Running the change again with the same file ends it; until then nothing approves the file, and
nothing asks again. And the yes to a text the owner's page showed: the bytes approved are the
ones of the mark the page gave, and of the mark the change on record asked about, with or without
`--shown`."""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.criteria import digest, waits

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.criteria.where import Here
    from lem.records.record import Record


def unmoved(here: Here, record: Record, raw: bytes, path: Path) -> None:
    """Refuse the yes to the task's `criteria.md` while a change of it stopped between its
    record and its file: the wait that stands shows other bytes."""
    question = waits.question_of(record.task)
    shows = question.digest if question else None
    if path != here.sheet or shows is None:
        return
    if shows == digest.shown(raw):
        return
    raise Refusal(
        "changed-meanwhile",
        f"{path.name} is not the text the wait of {here.slug} shows",
        f'lem criteria change {here.slug} --file FILE --words "HIS NOTE" again with the same '
        "file ends the change; then put the criteria to him again",
    )


def unchanged_since(path: Path, raw: bytes, shown: str | None, record: Record) -> None:
    """Refuse a file whose bytes are not the ones the owner's page showed: the mark `shown`
    the page gave, and the mark of the change on record, which his page showed too. A full
    read of 2026-12-01 found that a yes with no `--shown` approved a text edited after the
    change asked about it."""
    question = waits.question_of(record.task)
    asked = question.digest if question else None
    marks = (mark for mark in (shown, asked) if mark is not None)
    differs = [mark for mark in marks if mark != digest.shown(raw)]
    if not differs:
        return
    raise Refusal(
        "shown-changed",
        f"{path.name} changed since the page showed it (the page showed {differs[0]}): "
        "nothing was approved",
        "read the criteria again, then approve",
    )
