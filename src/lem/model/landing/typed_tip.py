"""The tip the owner's typed "merge" passes (`docs/plans/2026-12-05-one-question-one-place.md`,
criterion 5): the tip of the merge question his Inbox holds now, or the proposed tip when a
refusal of it is kept. After a refusal the board's server sends the refusal as a note and asks no
merge question of that tip (`addons/inbox/merges.py`, `review_of`), and only his word merges it
(`merge_asked.github_refusal`), so his word is for the proposed tip.
"""

from typing import TYPE_CHECKING

from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.records.record import Record


def typed_tip(record: Record, inbox_tip: str | None) -> str | None:
    """The tip the owner's typed "merge" passes: the proposed tip when a refusal of it is
    kept, else `inbox_tip`, the tip of the merge question his Inbox holds now."""
    landing = record.landing or Landing()
    proposed, refused = landing.proposed, landing.refused
    if proposed is None or refused is None or refused.tip != proposed.tip:
        return inbox_tip
    return proposed.tip
