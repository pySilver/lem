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

from lem.model.landing import merge_approval, merge_front, merge_standing

if TYPE_CHECKING:
    from lem.kernel.errors import Refusal
    from lem.model.landing.merge_asked import Asked
    from lem.records.base import Moment
    from lem.records.landing.record import Landing
    from lem.records.record import Record


def keeps(record: Record, refused: Refusal, asked: Asked) -> bool:
    """Whether this refusal keeps the owner's word: his own, refused for the front, with no
    approval of his that stands already (`merge_approval.stands`)."""
    return (
        refused.code == merge_front.CODE
        and merge_standing.word(asked)
        and merge_approval.stands(record).standing is None
    )


def kept(record: Record, refused: Refusal, asked: Asked, now: Moment) -> Landing | None:
    """The landing with the owner's word kept as his approval that stands since `now`, and
    with no refusal kept for its tip; None when the refusal keeps nothing. Whether an approval
    of his stands already is read with that refusal gone, as his word clears it."""
    landing = record.landing
    proposed = landing.proposed if landing else None
    if landing is None or proposed is None:
        return None
    left = cleared(landing)
    if not keeps(replace(record, landing=left), refused, asked):
        return None
    return replace(left, standing=merge_approval.granted(proposed, asked.via, now))


def cleared(landing: Landing) -> Landing:
    """The landing with no refusal kept for the proposed tip, which his word clears."""
    old, proposed = landing.refused, landing.proposed
    same = old is not None and proposed is not None and old.tip == proposed.tip
    return replace(landing, refused=None) if same else landing
