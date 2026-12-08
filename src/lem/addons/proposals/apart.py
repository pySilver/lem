"""A scan's proposals pass into an item of their own: `lem proposals verdict` refuses an area
that passes a scan's proposal with one of the night or the retro (the plan of 2026-12-08,
question 11).

Lem 0.4.26, the release before, reads no name `scan of DATE #N`: its head reader gives no
proposal for an item that names one, so its drop would refuse the retro's part of a mixed item
too. An item of a scan's proposals alone it shows and refuses to drop whole, and the owner
removes it by hand.
"""

from typing import TYPE_CHECKING

from lem.addons.proposals import names
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from lem.addons.proposals.item_text import Entry

# The kind whose proposals an item holds apart from the others.
SCAN = "scan"


def mixes(entries: list[Entry]) -> bool:
    """Whether the proposals of an area, by their names, hold a scan's beside another kind."""
    parsed = (names.parsed(name) for name, _ in entries)
    kinds = {named.kind for named in parsed if named is not None}
    return SCAN in kinds and len(kinds) > 1


def refused(areas: dict[str, list[Entry]]) -> None:
    """Refuse the areas that passed, each with its proposals, when one holds a scan's proposal
    beside one of another kind."""
    found = areas.items()
    mixed = sorted(area for area, entries in found if mixes(entries))
    if not mixed:
        return
    named = ", ".join(mixed)
    raise Refusal(
        "verdict-mixed",
        f"`passed` mixes a scan's proposals with the night's or the retro's in the area "
        f"{named}: a scan's proposals pass into an item of their own",
        "give the scan's proposals an area apart from the night's and the retro's, and a "
        "title for it",
    )
