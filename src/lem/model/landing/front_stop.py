"""The stop lines of the server's run of the front of the merge line
(`docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`, tasks 1 and 3): the run
writes one state line (`StateNoted` with its `line` and `head`) for the step that stopped it, a
fixed line for each kind, and the readers here tell them apart by their words.

A conflict of the rebase, a changed tree (git's merge of the authorized tip onto the new base is
not the tree of the rebased tip) and a red run of the checks on the new base take the task out of
the front (`OUT`), as a red recheck's refusal does (`merge_recheck.repair`): it waits out of the
line until a proposal after the line, which its builder's repair or the review of the changed
tree makes, and a round that held such a line gives no priority in the line
(`merge_recheck.rechecks`). A step the run does not take itself (`STEP`), a step's own
refusal or a fault (`REFUSED`) and a new proposal that does not keep the authority of the merge
(`JUDGED`) give the step to the task's session and keep the task's place. The review rounds and
the silent attempts that its limits count after a changed tree or a red run are those after the
line (`COUNTED`, `review_due.counted`), so that the review of the changed change runs also after
two rounds.

The run's start line (`START`, which `begin.FRONT` names) opens the round that the server's run
starts, and every stop line (`STOPS`) after it gives each step left in the round to the task's
session (`front_round.py`); a kind of stop that the run adds goes into `STOPS`.
"""

from typing import TYPE_CHECKING

from lem.records.journal.task import StateNoted

if TYPE_CHECKING:
    from collections.abc import Collection

    from lem.records.base import Moment
    from lem.records.record import Record

START = "the board's server rebases the task at the front of the merge line onto the moved base"
HEAD = "the server's run at the front of the merge line stopped"
CONFLICT = f"{HEAD}: the rebase onto the new base met a conflict, and was undone"
TREE = (
    f"{HEAD}: git's merge of the approved tip onto the new base is not the tree of the "
    "rebased tip"
)
RED = f"{HEAD}: the checks on the new base did not pass"
STEP = f"{HEAD} at a step the server does not take: the task's session takes it"
REFUSED = f"{HEAD}: a step refused or failed, and the task's session takes it"
JUDGED = (
    f"{HEAD}: the new proposal does not keep the authority of the merge, and the task's "
    "session takes the next step"
)
# The stops that take the task out of the front until a proposal after them.
OUT = frozenset((CONFLICT, TREE, RED))
# Every stop of the run, after which each step left in its round is the session's.
STOPS = frozenset((*OUT, STEP, REFUSED, JUDGED))
# The stops after which the limits of the review count again.
COUNTED = frozenset((TREE, RED))


def newest(record: Record, lines: Collection[str]) -> StateNoted | None:
    """The newest stop line of one of `lines` in the task's journal, None when there is none."""
    found = [
        entry
        for entry in record.journal
        if isinstance(entry, StateNoted) and entry.line in lines
    ]
    return found[-1] if found else None


def out(record: Record) -> StateNoted | None:
    """The stop line that keeps the task out of the front of the merge line: the newest line
    of `OUT`, while no proposal came after it; None otherwise."""
    line = newest(record, OUT)
    proposed = record.landing.proposed if record.landing else None
    if line is None or (proposed is not None and proposed.at > line.at):
        return None
    return line


def since(record: Record) -> Moment | None:
    """The moment of the newest stop line after which the limits of the review count again
    (`COUNTED`); None when there is none."""
    line = newest(record, COUNTED)
    return None if line is None else line.at


def after(record: Record, began: Moment) -> bool:
    """Whether any stop line of the server's run (`STOPS`) was written at or after `began`."""
    return written_since(record, STOPS, began)


def held_in(record: Record, began: Moment) -> bool:
    """Whether a stop line that takes the task out of the front was written at or after
    `began`, the start of its round."""
    return written_since(record, OUT, began)


def written_since(record: Record, lines: Collection[str], began: Moment) -> bool:
    """Whether a stop line of one of `lines` was written at or after `began`."""
    return any(
        isinstance(entry, StateNoted) and entry.line in lines and entry.at >= began
        for entry in record.journal
    )
