"""What the merge under its lock (`merge.py`) decides on: what the forge shows of an intent on
record, and the decision of a new call. The gathering of the world includes the reads of git and
the forge, and the decision reads git once more (`merge_world.checks_tree`); who merges is read
from the settings last, right before the decision, so a line the owner wrote during those reads
counts for this merge, and a line written after that last read counts from the next merge."""

from typing import TYPE_CHECKING

from lem.app.criteria import protected
from lem.app.landing import merge_world
from lem.app.landing.world import land_now
from lem.model.landing import merge
from lem.model.landing.reconcile import Found, reconciled

if TYPE_CHECKING:
    from lem.app.landing.frame import Context
    from lem.kernel.errors import Refusal
    from lem.model.landing.merge_asked import Asked
    from lem.model.landing.merge_call import Merging
    from lem.records.landing.merge import MergeIntent
    from lem.records.record import Record


def decided(context: Context, record: Record, asked: Asked) -> Refusal | Merging:
    """The merge to call for `asked`, or why not (`merge.decide`), on the world gathered, the
    tree of the checks' base, and who merges now (`world.land_now`), read after that tree."""
    protected.checked(
        context.ports.git,
        context.workspace.checkout,
        record.task.criteria,
        context.world.tip,
    )
    tree = merge_world.checks_tree(context)
    now = land_now(context.workspace, context.world)
    return merge.decide(record, now, asked, tree)


def shown(context: Context, intent: MergeIntent) -> Refusal | Found:
    """What the forge shows of the intent on record: the merge, the queue, the queue's end,
    the end of a closed request, or the refusal that keeps the intent."""
    trees = merge_world.trees_of(context, context.world.pull)
    return reconciled(context.record, context.world, intent, trees)
