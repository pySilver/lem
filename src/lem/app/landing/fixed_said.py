"""What `lem land run` prints where it stops (`fixed_run.py`): the steps it took, the step due
now with who takes it and why, the refusal of the step that ended it as that step gave it (its
code, why and fix, never a general next step in its place), and the test processes of a run
before it that still run; the line of the run of the checks it took; and the due step's own
command only when nothing refused."""

from typing import TYPE_CHECKING

import msgspec

from lem.app.landing import following, step_release
from lem.kernel.envelope import Envelope, Refused
from lem.model.landing.world import Due
from lem.records.base import Frozen
from lem.records.journal.landing import CheckEnd

if TYPE_CHECKING:
    from lem.kernel.errors import Refusal
    from lem.records.record import Record


class Ran(Frozen, frozen=True, kw_only=True):
    """What `lem land run` did and where it stopped."""

    ran: tuple[str, ...]
    due: Due
    refused: Refused | None = None
    left: tuple[int, ...] = ()


def ended(record: Record, outcome: Ran) -> Envelope:
    """What the command prints of `outcome`, for the task of `record`."""
    step_release.reportable(record, outcome.due)
    then = None
    if outcome.refused is None and not outcome.left:
        then = following.following(record.task.slug, outcome.due)
    return Envelope(
        ok=True,
        outcome=msgspec.Raw(msgspec.json.encode(outcome)),
        say=checks_line(record, outcome),
        following=then,
    )


def checks_line(record: Record, outcome: Ran) -> str | None:
    """The line of the run of the checks the command took, as its end wrote it."""
    if "checks" not in outcome.ran:
        return None
    ends = [entry for entry in record.journal if isinstance(entry, CheckEnd)]
    return ends[-1].say if ends else None


def refused_of(refusal: Refusal) -> Refused:
    """The refusal of the step that ended the command, as that step gave it."""
    return Refused(code=refusal.code, why=refusal.why, fix=refusal.fix)
