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
    """The settled review, if any, of a merge that waits for the owner: the read that counts,
    which keeps his row and his question through a move of origin's base; with a verdict of
    `merge`, why the landing rules give the merge to him in place of its why. None while the
    gap it names is the task's session's: due for a builder, or while its builder works; and
    while a newer text of the pull request waits for the forge (`text_waits`), so he never
    reads a call over a text that lacks an option Lem took for him (decision 9 of
    `docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`)."""
    landing = look.record.landing or Landing()
    read = merging.counted(look)
    waits = landing.proposed is not None and landing.proposed.text_waits is not None
    if landing.intent is not None or read is None or waits:
        return None
    if read.verdict != "merge":
        return None if merging.gap_of_session(look) else read
    why = merging.owner_reason(look)
    return None if why is None else replace(read, why=why)
