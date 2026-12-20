"""The merge agent's review that a merge waiting for the owner asks him about
(`merging.counted`, the read that counts on origin's base as last fetched): the rows of what
waits, the Inbox's question and the board's review card read it."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.owner import merging
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.owner.looks import Look
    from lem.records.landing.propose import MergeRead


def calling(look: Look) -> MergeRead | None:
    """Give the settled read that keeps his call through a moved base, with the reason a merge
    verdict still needs him. Wait for the builder and for pending pull request text
    (`text_waits`) so the owner sees every option Lem took for him.
    """
    landing = look.record.landing or Landing()
    waits = landing.proposed is not None and landing.proposed.text_waits is not None
    if landing.intent is not None or waits:
        return None
    return review(look)


def review(look: Look) -> MergeRead | None:
    """The review a reply must match, even while the Inbox withholds the question for
    a pending edit or a merge call whose outcome needs the owner's check."""
    read = merging.counted(look)
    if read is None:
        return None
    if read.verdict != "merge":
        return None if merging.gap_of_session(look) else read
    why = merging.owner_reason(look)
    return None if why is None else replace(read, why=why)
