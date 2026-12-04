"""The criteria's ask written before its send (`docs/plans/2026-12-04-questions-on-plannotator.md`,
"The criteria answer"): drafted from the task's `criteria.md` (`criteria_draft.py`), stored once as
`ask/ID/question.md` with the copy of the criteria it attaches beside it, bound to the wait that
stands, and kept in the record, where each older criteria's ask that still waits is withdrawn in the
same write."""

from functools import partial
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.asks import criteria_draft, stored
from lem.app.decisions.writing import updated
from lem.kernel import clock, files
from lem.model.asks import criteria_text, made, reading

if TYPE_CHECKING:
    from lem.app.criteria.where import Here
    from lem.records.asks import Ask
    from lem.records.record import Record


def copy_of(ask: Ask) -> str:
    """The path of the copy of the criteria in the ask's folder."""
    return str(PurePosixPath(ask.path).with_name(criteria_draft.COPY))


def stored_ask(
    here: Here, record: Record, draft: criteria_draft.Drafted
) -> tuple[Ask, str]:
    """The task's next ask of the draft, its file and the copy stored once; and its digest."""
    number = len(record.task.asks) + 1
    parsed = reading.read(draft.markdown, str(here.sheet))
    ask = made.made(here.slug, number, parsed, draft.kind, clock.now())
    digested = stored.stored(draft.markdown, here.sheet, here.folder, ask)
    files.write_whole(here.folder / copy_of(ask), draft.copy.encode())
    return ask, digested


def written(here: Here, record: Record, raw: bytes, session: str | None = None) -> Ask:
    """The criteria's ask on record with its stored file and its copy, before any send; the
    session's part `session` above the criteria."""
    draft = criteria_draft.drafted(here, record, raw, session)
    wait = criteria_text.wait_of(record.task, draft.shown)
    ask, digested = stored_ask(here, record, draft)
    bound = made.bound(ask, digested, replaces=None, criteria=wait)
    ask = replace(bound, attachments=(copy_of(ask),))
    updated(here.workspace.state, here.slug, partial(criteria_text.kept_with, ask=ask))
    return ask
