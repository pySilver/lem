"""What the folder of a summarized task holds, as the folder says it now (`board_task.files_line`
on `main`): with no file beside its small record, what stayed and the rule that removed the rest,
with `state.keep_days` as the settings give it now; with files beside it, only how many.

The small record is what the retention of a release before kept (`store/retention/rules.py`;
this release deletes an old task whole, `store/retention/wipe.py`): `task.json`, whose fields
hold the task's state, its pull request, its ticket and the task it was resumed from, and beside
it the request, `task.md`, the criteria, `criteria.md`, and the merge review, `merge-review.md`,
each named when the folder holds it.
"""

from typing import TYPE_CHECKING

from lem.board.inputs.names import plural
from lem.store.retention import rules

if TYPE_CHECKING:
    from lem.board.views.world import Seen

REQUEST = "task.md"
CRITERIA = "criteria.md"
REVIEW = "merge-review.md"


def files_line(seen: Seen, keep_days: int | None) -> str:
    """The folder's line of the summarized task of `seen`."""
    record = f"its small record: {listed(kept_words(seen))}"
    left = [name for name in seen.files if not rules.kept(name)]
    if left:
        verb = "is" if len(left) == 1 else "are"
        return f"{plural(len(left), 'file')} of its folder {verb} still there beside {record}."
    if keep_days:
        days = (
            f"after {plural(keep_days, 'day')} in which nothing of it happened "
            "(state.keep_days, as the settings say now)"
        )
    else:
        days = (
            "after state.keep_days days in which nothing of it happened (the settings "
            "do not read now, so the board does not say that number)"
        )
    return (
        f"What stayed of its folder is {record}. Its other files left: "
        f"Lem keeps only this record of an ended task {days}."
    )


def kept_words(seen: Seen) -> list[str]:
    """What stayed of the small record: its state, its request, its criteria and its merge
    review when the folder holds them, its pull request when it had one, its ticket and the task
    it was resumed from, each from the record but the three documents."""
    task, landing = seen.record.task, seen.record.landing
    named = (
        ("its request", REQUEST in seen.files),
        ("its criteria", CRITERIA in seen.files),
        ("its merge review", REVIEW in seen.files),
        ("its pull request", landing is not None and landing.pull is not None),
        ("its ticket", task.ticket is not None),
        ("the name of the task it was resumed from", task.resumed_from is not None),
    )
    return ["its state", *(said for said, held in named if held)]


def listed(parts: list[str]) -> str:
    """Parts of one sentence: `a`, `a and b`, `a, b and c`."""
    if len(parts) == 1:
        return parts[0]
    *firsts, last = parts
    first = ", ".join(firsts)
    return f"{first} and {last}"
