"""The parts of the criteria's ask above the criteria (`model/asks/criteria_above.py`): the
session's own part, the file of `lem ask put SLUG --criteria --above FILE`, read and checked as
an ask's file is, and the task's `directions.md`, with the parts Lem reads from the record, the
reason of `mode.not_his` among them.

The session's part opens no block of the Inbox (a `:::` line), leaves no code fence open, and
names only pictures that are there; each picture is then named by its absolute path, so that the
ask's stored file copies it as it copies one of `criteria.md`. Every fault refuses the ask before
anything is written. The parts together are checked for a fence left open as the criteria are,
since a fence that never closes would cover the criteria and the question under them.
"""

from typing import TYPE_CHECKING

from lem.app.asks import stored
from lem.app.criteria import mode
from lem.kernel.errors import Refusal
from lem.model.asks import criteria_above, criteria_text, pictures
from lem.model.criteria import digest, inbox_fences
from lem.model.criteria.unblocked import unblocked

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.criteria.where import Here
    from lem.records.record import Record

DIRECTIONS = "directions.md"
ABOVE = "the parts above the criteria"
FIX = (
    "write the session's part as Markdown with no ::: line, every code fence closed and each "
    "picture there, then run lem ask put SLUG --criteria --above FILE again"
)


def text_of(path: Path) -> str:
    """The session's part; refused when it cannot be read."""
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise Refusal(
            "above-file",
            f"the session's part {path} cannot be read: {error}",
            "write the part above the criteria to a file, then name it with --above",
        ) from error


def faults_of(text: str, path: Path) -> None:
    """Refuse the session's part `text`, the file `path`, when it holds a line that opens a
    block of the Inbox or a picture that is not there, each named."""
    faults = list(stored.missing(text, path))
    if unblocked(text) != text:
        faults.insert(0, "a line that opens a block of the owner's Inbox (:::)")
    if faults:
        listed = "; ".join(faults)
        raise Refusal("above-markdown", f"{path} holds {listed}", FIX)


def session_of(path: Path | None) -> str | None:
    """The session's part of the file `path`, checked, each local picture named by its
    absolute path; None with no file."""
    if path is None:
        return None
    text = text_of(path)
    faults_of(text, path)
    inbox_fences.checked(text, str(path))
    found = stored.sources(text, path)
    return pictures.moved(text, {named: str(found[named]) for named in found})


def checked(here: Here, raw: bytes, path: Path | None) -> str | None:
    """Before the ask is written: the criteria `raw` wait for an ask, and the session's part of
    `path` is checked and given while the newest read of this text doubts a criterion."""
    task = here.read().task
    criteria_text.wait_of(task, digest.shown(raw))
    session = session_of(path)
    refusal = criteria_above.refused(task, session)
    if refusal is not None:
        raise refusal
    return session


def directions_of(folder: Path) -> str | None:
    """The task's `directions.md` of its folder `folder`, or None when there is none."""
    path = folder / DIRECTIONS
    return path.read_text(encoding="utf-8") if path.is_file() else None


def above_of(here: Here, record: Record, text: str, session: str | None) -> str | None:
    """The parts above the criteria `text` of the task of `record`, with the line that says why
    its request is not the owner's own sentence (`mode.not_his`), checked for a fence left
    open; None when there is none."""
    above = criteria_above.above_of(
        record.task,
        text,
        session,
        directions_of(here.folder),
        mode.not_his(record),
    )
    if above is not None:
        inbox_fences.checked(above, ABOVE)
    return above
