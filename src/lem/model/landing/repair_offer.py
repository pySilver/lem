"""The merge agent's fix that the owner's Repair at the merge call sends to its builder.

His Repair sends only the fix of the question he answered. The Inbox binds each merge question
to the identity of the merge agent's read it showed (`identity`, the digest of the read's
record), so a reply on a question whose read no longer counts starts nothing. A read offers a
fix only beside no `Check:`, which is the owner's look (`fix_of`). The lines that name what his
repair makes give the agent's fix with his note, and his own words on a repair with no fix
(`shown`).
"""

from typing import TYPE_CHECKING

import msgspec

from lem.kernel.files import digest

if TYPE_CHECKING:
    from lem.records.landing.propose import MergeRead
    from lem.records.landing.repair import OwnerRepair


def identity(read: MergeRead | None) -> str | None:
    """The identity of the merge agent's read `read` that a merge question shows: a new read
    changes the question with no new tip. None with no read."""
    return digest(msgspec.json.encode(read)) if read else None


def fix_of(read: MergeRead | None) -> str | None:
    """The fix the read's offer proposes, which a bare Repair sends; None with no read, no
    offer, or an offer of what only the owner can check."""
    offer = None if read is None else read.offer
    if offer is None or offer.check is not None:
        return None
    return offer.fix


def shown(repair: OwnerRepair) -> str | None:
    """What his repair's builder makes, on one line of its own: the merge agent's fix, with
    his note when he wrote one; his own words on a repair with no fix; None while it waits."""
    if repair.fix is None:
        return repair.what
    if repair.note is None:
        return repair.fix
    return f"{repair.fix}; the owner's note: {repair.note}"
