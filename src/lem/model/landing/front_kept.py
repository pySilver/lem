"""What the owner's own word keeps when it is refused because another task holds the front of
the merge line (`merge_front.py`): his approval that stands for the tip he saw, with the
reasons and criteria he saw, as a word refused for a moved base keeps it
(`merge_standing.kept`). The task joins the line by the moment of his word, and the board's
server merges it after the front with no second approval; on a base that moved, it takes its
run of the checks when it holds the front.

A refusal kept for that tip (GitHub's, Lem's of the merge agent's merge) waited for his word,
and goes. An approval that already stands keeps its moment, so a second word does not move
the task back in the line. The merge agent's merge and the server's standing merge keep
nothing.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.landing import merge_front, merge_standing
from lem.records.landing.propose import Standing

if TYPE_CHECKING:
    from lem.kernel.errors import Refusal
    from lem.model.landing.merge_asked import Asked
    from lem.records.base import Moment
    from lem.records.landing.record import Landing
    from lem.records.record import Record


def keeps(record: Record, refused: Refusal, asked: Asked) -> bool:
    """Whether this refusal keeps the owner's word: his own, refused for the front, with no
    approval of his that stands already."""
    return (
        refused.code == merge_front.CODE
        and merge_standing.word(asked)
        and merge_standing.standing_of(record) is None
    )


def kept(record: Record, refused: Refusal, asked: Asked, now: Moment) -> Landing | None:
    """The landing with the owner's word kept as his approval that stands since `now`, and
    with no refusal kept for its tip; None when the refusal keeps nothing."""
    landing = record.landing
    proposed = landing.proposed if landing else None
    if landing is None or proposed is None or not keeps(record, refused, asked):
        return None
    standing = Standing(
        tip=proposed.tip,
        reasons_digest=merge_standing.digest_of(proposed.reasons, proposed.contract),
        by_act=asked.via,
        at=now,
    )
    old = landing.refused
    left = None if old is not None and old.tip == proposed.tip else old
    return replace(landing, standing=standing, refused=left)
