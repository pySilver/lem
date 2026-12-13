"""The refusals of the board server's merge that come before its evidence is read: the tip
it was asked for is not the proposed one, or the step is not due (the live rule names a new
round, or the merge agent's read of the base as it is now). Each is kept on the record as the
merge keeps any refusal (`reconcile.kept`), so that the board's next look shows a row with its
why and the server does not ask again every few minutes in silence; the board's rule and the
live rule disagreed, and the record says so.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.landing import merge_step, merge_word, reconcile
from lem.model.landing import front_round, merge, merge_standing
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.frame import Context
    from lem.kernel.envelope import Envelope
    from lem.kernel.errors import Refusal
    from lem.model.landing.merge_asked import Asked
    from lem.model.landing.world import Due


def server_kept(context: Context, refusal: Refusal, asked: Asked) -> Refusal:
    """The refusal of a merge the board's server asked for, before its evidence was read,
    kept on the record as the merge keeps any refusal (`reconcile.kept`): the one place for
    each early refusal of the server's merge of the proposed tip. Nothing is kept for a merge
    asked another way, for a request of another tip than the proposed one (a request older
    than the proposal, which says nothing of the tip now), or while a merge call is on record,
    which its reconcile answers."""
    record = context.record
    landing = record.landing or Landing()
    proposed = landing.proposed
    if asked.via != "server" or proposed is None or landing.intent is not None:
        return refusal
    if asked.tip not in {None, proposed.tip}:
        return refusal
    return reconcile.kept(context, record, refusal, asked)


def not_due(context: Context, refusal: Refusal, due: Due, *, asked: Asked) -> Refusal:
    """The server's merge refused as not due: kept under the kind its due step says
    (`merge_standing.not_due`), but for a start that the board's server takes by the rule of
    the front's run, and the refusal as said."""
    served = front_round.starts(context.record, front_round.of_world(context.world))
    kept = merge_standing.not_due(refusal, due, served=served)
    if kept is not None:
        server_kept(context, kept, asked)
    return refusal


def landed(folder: Path, slug: str, action: merge_step.Act, asked: Asked) -> Envelope:
    """The merge step of `asked` with its act `action`: taken beside the merge agent's read
    on the owner's word (`merge_word.admits`), and its refusal as not due kept (`not_due`)."""
    hooks = merge_step.Hooks(
        admits=partial(merge_word.admits, asked), kept=partial(not_due, asked=asked)
    )
    return merge_step.landed(folder, slug, merge.STEP, action, hooks)
