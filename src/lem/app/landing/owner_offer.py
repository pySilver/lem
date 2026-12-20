"""The review that an Inbox Merge or Repair answers, and the job a Repair gives the builder.

Check the reply against the review the question showed. A typed Repair takes the fix of the
read that counts now. Keep the owner's note apart from the merge agent's fix (`repair_offer`).

The question binds the read as the Inbox shows it (`merge_calls.review`, which gives a merge
verdict Lem's reason why the merge is still his). The edit of the pull request must finish
first. A merge over a lost answer already passed `merge_word.explicit` under the lock.
"""

from typing import TYPE_CHECKING

from lem.app.owner import reply_older
from lem.kernel.errors import Refusal
from lem.model.landing import counted_read, repair_offer
from lem.model.owner import merge_calls
from lem.model.owner.looks import Look, MergeBasis

if TYPE_CHECKING:
    from lem.app.landing.frame import Context
    from lem.app.owner import word
    from lem.records.landing.propose import MergeRead
    from lem.records.landing.repair import OwnerRepair
    from lem.records.owner_word import OwnerWord


def offered(context: Context, heard: word.Heard, shown: str | None) -> str | None:
    """The merge agent's fix his Repair sends: the fix of the read that counts now, which his
    typed word came after, or which the merge question he replied on showed (`shown`); None
    when it showed none. A reply on a question of a read that no longer counts is refused."""
    if heard.word.source != "reply":
        return repair_offer.fix_of(counted_read.counted(context.record, context.world))
    return repair_offer.fix_of(check_read(context, heard.word, shown))


def check_read(
    context: Context, proof: OwnerWord, shown: str | None
) -> MergeRead | None:
    """Check a Merge or Repair against the review its question showed. A legacy question
    with no digest binds only the tip and never supplies a fix."""
    if shown is None:
        return None
    read = shown_read(context)
    slug = context.record.task.slug
    if shown != repair_offer.identity(read):
        raise older(slug, proof)
    landing = context.record.landing
    proposed = landing.proposed if landing else None
    if proposed is not None and proposed.text_waits is not None:
        raise Refusal(
            "text-waits",
            f"the review matches the owner's reply {proof.reply}. GitHub still needs "
            f"the new pull request text for {slug}",
            "the board retries the edit. After it succeeds, try the same reply again",
        )
    return read


def shown_read(context: Context) -> MergeRead | None:
    """The merge agent's read as the Inbox's merge question shows it now
    (`addons/inbox/merges.review_of`), on the landing's world: the read that counts, with
    Lem's reason on a merge verdict that is still the owner's."""
    world = context.world
    basis = MergeBasis(
        tree=world.base_tree,
        base=world.base,
        land=world.rules.land,
        own_land=world.rules.own_land,
        feature=world.feature is not None,
        front=world.front,
    )
    return merge_calls.review(Look(record=context.record, basis=basis))


def older(slug: str, proof: OwnerWord) -> Refusal:
    """His reply arrived before the Inbox replaced the old review's question."""
    return Refusal(
        reply_older.OLDER,
        f"the owner's reply {proof.reply} answers a merge question of {slug} for an older "
        "review: nothing merged, no builder starts. The question of the newer review goes "
        "to his Inbox thread",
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
