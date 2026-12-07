"""`lem criteria rewrite SLUG --number N --was TEXT --now TEXT --by PERSONA`: a persona's rewrite
of a criterion's sentence that keeps its rule, taken while the criteria wait for the owner's
first yes after the personas' read (criterion 5 of
`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`; the owner's ruling "When the
personas flag a criterion and give a rewrite that keeps its rule, the rewrite is taken").

It writes in the order of `lem criteria change --file` (`change.py`): under the criteria's lock,
the record first, then `criteria.md` with the sentence of criterion N replaced and its case kept.
Run again with the same words, it ends a rewrite that stopped between the two: a file that still
shows `--was` is written, and a file at `--now` changes nothing. A `--was` that is not criterion
N's sentence now, and no such stopped rewrite, is refused, and so is any call after an approval.
His page shows the sentence marked as changed with the one before under it
(`model/asks/rewrite_marks.py`), and the read stays the read of the rewritten text
(`model/criteria/rewrites.py`).
"""

from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.criteria import texts, where
from lem.app.decisions.writing import Change, written
from lem.kernel import clock, files
from lem.model.criteria import digest, rewrite_taken, rewrite_words
from lem.records.base import Frozen

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    from lem.model.criteria.rewrite import Asked
    from lem.records.record import Record

# The new text of `criteria.md`, and whether the call ends a rewrite that stopped.
type Outcome = tuple[str, bool]
WAITING = "the criteria that wait for the owner's yes"


class Rewritten(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """A rewrite as the command says it: the task, the criterion, its sentence before and
    after, the persona, whether this call ended a rewrite that stopped, whether it wrote the
    file, and the mark of the file's bytes now."""

    task: str
    number: int
    was: str
    now: str
    by: str
    resumed: bool
    wrote: bool
    shown: str


def with_rewrite(
    record: Record, *, asked: Asked, now: datetime, sides: tuple[str, str]
) -> Record:
    """The record with the rewrite on it, taken at `now` from the first text of `sides` to the
    second."""
    return replace(record, task=rewrite_taken.taken(record.task, asked, now, sides))


def making(asked: Asked, text: str, record: Record) -> tuple[Change | None, Outcome]:
    """The record's write of the rewrite, for the record as it is, and the new text with
    whether this call ends a stopped rewrite; no write for a rewrite on record already."""
    task = record.task
    refusal = rewrite_taken.approved(task)
    if refusal is not None:
        raise refusal
    if rewrite_taken.stopped(task, asked) is not None:
        return None, (rewrite_words.ended_text(asked, text), True)
    new = rewrite_words.new_text(asked, text)
    refusal = rewrite_taken.unread(task, text)
    if refusal is not None:
        raise refusal
    sides = (text, new)
    return partial(with_rewrite, asked=asked, now=clock.now(), sides=sides), (
        new,
        False,
    )


def taken(folder: Path, slug: str, asked: Asked) -> Rewritten:
    """`lem criteria rewrite`: the record first, then the file."""
    rewrite_words.checked(asked)
    here = where.acting_of(folder, slug)
    with here.held():
        text = texts.text_of(texts.bytes_of(here.sheet, WAITING), here.sheet)
        made = partial(making, asked, text)
        new, again = written(here.workspace.state, slug, made)
        if new != text:
            files.write_whole(here.sheet, new.encode())
    return Rewritten(
        task=slug,
        number=asked.number,
        was=" ".join(asked.was.split()),
        now=" ".join(asked.now.split()),
        by=asked.by,
        resumed=again and new != text,
        wrote=new != text,
        shown=digest.shown(new.encode()),
    )
