"""The merge agent's fix that the owner's Repair at the merge call sends (`lem land repair`), and
the job its builder gets: the fix of the read that counts now, which his typed word came after or
the merge question he replied on showed (`repair_offer`), with his note apart from it as his own
words. A reply on a question whose read no longer counts starts nothing.
"""

from typing import TYPE_CHECKING

from lem.app.owner import reply_older
from lem.kernel.errors import Refusal
from lem.model.landing import counted_read, repair_offer

if TYPE_CHECKING:
    from lem.app.landing.frame import Context
    from lem.app.owner import word
    from lem.records.landing.repair import OwnerRepair
    from lem.records.owner_word import OwnerWord


def offered(context: Context, heard: word.Heard, shown: str | None) -> str | None:
    """The merge agent's fix his Repair sends: the fix of the read that counts now, which his
    typed word came after, or which the merge question he replied on showed (`shown`); None
    when it showed none. A reply on a question of a read that no longer counts is refused."""
    read = counted_read.counted(context.record, context.world)
    fix = repair_offer.fix_of(read)
    if heard.word.source != "reply":
        return fix
    if shown is not None and shown != repair_offer.identity(read):
        raise older(context.record.task.slug, heard.word)
    return None if shown is None else fix


def older(slug: str, proof: OwnerWord) -> Refusal:
    """The refusal of his Repair on a merge question whose read no longer counts: a newer
    read of the merge agent's replaces it, and its question goes to his Inbox thread."""
    return Refusal(
        reply_older.OLDER,
        f"the owner's reply {proof.reply} answers a merge question of {slug} for a review of "
        "the merge agent's that no longer counts: no builder starts, and the question of the "
        "newer review goes to his Inbox thread",
        f"tell the owner in the Inbox thread of {slug} that his answer was for an older "
        "review, and wait for his answer to the question that waits now (lem land next "
        f"{slug} names it)",
    )


def job_of(repair: OwnerRepair) -> str:
    """What the builder of his repair makes, as its brief says it: the merge agent's fix and
    his note as his own words, or that he gave no note; his own words with no fix."""
    if repair.fix is None:
        return f"from his words: {repair.what!r}"
    note = (
        "the owner gave no note"
        if repair.note is None
        else f"the owner's note, his own words, which add to it: {repair.note!r}"
    )
    return f"the merge agent's proposed fix: {repair.fix!r}; {note}"
