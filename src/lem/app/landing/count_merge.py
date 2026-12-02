"""His merge in the count of questions (`store/count.py`): a read of the merge agent that
settled, after which the landing's rules give the merge to the owner (`merge.authority`, with
the world the step read), is a question that reached him. The count's line of its end is the
merge's write."""

from typing import TYPE_CHECKING

from lem.model.landing import merge
from lem.store import count, count_cards

if TYPE_CHECKING:
    from lem.app.landing.frame import Context
    from lem.records.landing.propose import MergeRead
    from lem.records.record import Record


def noted(context: Context, record: Record, read: MergeRead) -> None:
    """Append the line of his merge when, with `read` on `record`, the merge is his."""
    why = merge.authority(record, context.world)
    if why is not None:
        asked = count_cards.asked_merge(record.task.slug, read, why)
        count.appended(context.workspace.state, (asked,))
