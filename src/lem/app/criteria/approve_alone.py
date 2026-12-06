"""`lem criteria approve SLUG --file FILE --alone`: the approval of FILE without the owner
(`approve.py`), and in the same write each criteria's ask that still waits withdrawn, with "No
longer asked: the criteria were approved without you" and its withdrawal in the Inbox due
(`model/asks/criteria_asks.py`, `approved_alone`); then each effect the task's asks owe runs,
that withdrawal among them, refused with the approval on record when one fails, and left due for
the next `lem ask show`
(`docs/plans/2026-12-06-criteria-note-survives-go-alone.md`, task 1).

A note of his on the criteria keeps their ask open past "go alone" and "busy" until the session
reads it (`app/tasks/alone_acts.py`). His No closes the ask before this approval, through `lem
criteria change --typed --question`; a note the session keeps as a direction with no Yes of his,
and a note on the fast track, where `--typed` is refused, leave it open to this approval, which
closes it.
"""

from functools import partial
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.criteria import answer_asks, approve, where
from lem.app.decisions.writing import written
from lem.kernel import clock
from lem.model.asks import criteria_asks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.decisions.writing import Change
    from lem.ports.plannotator import Plannotator
    from lem.records.approvals import Approval
    from lem.records.record import Record


def withdrawn_after(change: Change, current: Record) -> Record:
    """The record after the approval `change`, with each criteria's ask that still waits
    withdrawn."""
    after = change(current)
    return replace(after, task=criteria_asks.approved_alone(after.task, clock.now()))


def making(
    here: where.Here, asked: approve.Asked, path: Path, record: Record
) -> tuple[Change, Approval]:
    """The approval without him of the file `path` for the record as it is, with the
    withdrawal of each criteria's ask that still waits, and what it approves."""
    change, approval = approve.make(here, asked, path, record)
    return partial(withdrawn_after, change), approval


def approved(folder: Path, slug: str, path: Path, plannotator: Plannotator) -> Approval:
    """Approve the criteria of the file `path` for the task `slug` without the owner, and run
    each effect the task's asks owe, the withdrawal of each criteria's ask that still waited
    among them."""
    here = where.acting_of(folder, slug)
    asked = approve.Asked(by="alone", path=path)
    state = here.workspace.state
    with here.held():
        made = written(state, slug, partial(making, here, asked, path))
    on_record = f"the approval without the owner is on record (approval {made.number})"
    answer_asks.ran(state, slug, plannotator, on_record)
    return made
