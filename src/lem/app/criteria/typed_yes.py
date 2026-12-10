"""`lem criteria approve SLUG --file FILE [--shown DIGEST]`: the owner's yes typed in the terminal,
with no question named (`docs/plans/2026-12-05-one-question-one-place.md`, task 2).

The approval answers each criteria's ask of the wait it ends in its own write (`approve.answered`);
then what those asks owe runs: the stop of their page that runs, and for an ask the Inbox took the
withdrawal of its question. One that fails stays due, and the command is refused with the approval
on record, as `--question` is (`answer_yes.py`). Before it, his yes waits for his earlier answer
in the Inbox, to a criteria's ask it took (`app/asks/inbox_first.py`).
"""

from typing import TYPE_CHECKING

from lem.app.asks import inbox_first
from lem.app.criteria import answer_asks, approve
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator import Plannotator
    from lem.records.approvals import Approval


def approved(
    folder: Path, slug: str, asked: approve.Asked, plannotator: Plannotator
) -> Approval:
    """Approve the criteria of `asked`, his yes, once no earlier answer of his waits in the
    Inbox (`app/asks/inbox_first.py`), then run what the criteria's asks owe."""
    state = places.workspace(folder).state
    inbox_first.criteria_checked(tasks.read(state, slug).task, None, plannotator)
    approval = approve.approved(folder, slug, asked)
    on_record = f"the owner's yes is on record (approval {approval.number})"
    answer_asks.ran(state, slug, plannotator, on_record)
    return approval
