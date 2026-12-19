"""Whether a review covers the change as it is now, and when
the request goes on without one (`land.due_of` on `main`).

A review covers the tip it read, the tip a clean rebase made of it (`model/landing/carry.py`),
and the commits that only add items `file` named in `items_after`, when Git proves their
history from the checked tip, or only add the items Lem filed in this landing (`landing.filed`),
when Git proves their history from the review's tip or the tip a clean rebase carried it to
(`filed_since`), so that a new run of the checks on those items keeps the cover. A review that
named tests out of reach (`out_of_reach`) covers too the one commit after its tip that only
deletes them, which git proves (`app/landing/trim_carry.py`, `World.trimmed_from`), and the
items `file` adds after that commit's checks. A short read of a later run's output, after a
failed run or of output no verdict binds, covers too what the review of the change under it
covers, which a clean rebase carries.
"""

from typing import TYPE_CHECKING, get_args

from msgspec.structs import replace

from lem.model.landing import carry, review_due, review_said
from lem.model.landing.world import Held

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.base import Moment, Sha
    from lem.records.landing.record import Landing
    from lem.records.landing.review import Reviewed

KINDS: tuple[review_said.Kind, ...] = get_args(review_said.Kind.__value__)
# Why the review holds after two attempts in a row that no source answered: the request goes on
# as not reviewed, which the merge agent does not merge.
QUIET = "not reviewed: two attempts in a row, and no source answered"


def covers(review: Reviewed, landing: Landing, world: World) -> bool:
    """Whether the review covers the tip (`read_cover`). A short read of a later run's output
    covers too what the review of the change under it covers (`carry.newest`, older than the
    read), so that a clean rebase, which carries only that review, keeps the read's cover; a
    short read is due only when that review leaves nothing open, so this widens no cover."""
    if read_cover(review, landing, world):
        return True
    if review.later_run is None:
        return False
    under = carry.newest(landing)
    return (
        under is not None and under.at < review.at and read_cover(under, landing, world)
    )


def read_cover(review: Reviewed, landing: Landing, world: World) -> bool:
    """Whether the review covers the tip by what it read: the tip it read, the tip `base`
    showed by git's merge to be that tip on this base (`carry.source`), the commit after it
    that only trims the tests it named out of reach, or the commit `file` made after either
    with only the items of its defects; after the tip it read or its carry, also after a new
    run of the checks (`filed_since`)."""
    if review.tip == world.own_item_removed_from:
        return True
    trimmed = world.trimmed_from if review.out_of_reach else None
    if review.tip in {world.tip, carry.source(landing, world), trimmed}:
        return True
    checked = landing.checked
    if checked is None or not world.items_from(checked.tip):
        return filed_since(review, landing, world)
    if review.tip in world.item_chain:
        return True
    carried = carry.source(landing, replace(world, tip=checked.tip))
    return review.tip == carried or filed_since(review, landing, world)


def covering(landing: Landing, world: World) -> Sha | None:
    """The tip of the newest answered review when it covers the tip of `world` on the base
    that tip is on (`landing.based`, else the world's): the tip it read, the tip an earlier
    clean rebase carried it to, the commit after it that only trims the tests it named out of
    reach, or the commits `file` made after any of them. `base` reads it
    before the mark of a rebase replaces the record of an earlier carry; None otherwise."""
    review, based = carry.newest(landing), landing.based
    if review is None:
        return None
    on = world if based is None else replace(world, base=based.base)
    return review.tip if covers(review, landing, on) else None


def too_small(
    review: Reviewed, landing: Landing, least: review_due.Floor
) -> str | None:
    """Why the review is less than the change gets at the least; the read of a resolution
    is sized by the round of the change before it."""
    sized = (review,)
    if review.of == "resolution":
        sized = review_due.rounds(landing)[-1:]
    floor = max(KINDS.index(least.kind), KINDS.index(review.floor))
    small = [one.kind for one in sized if KINDS.index(one.kind) < floor]
    if not small:
        return None
    return f"it was {small[0]}, and this change gets {KINDS[floor]} at the least"


def resolution_held(landing: Landing) -> Held | None:
    """The request goes on, not reviewed, after two silent reads of a resolution; None while
    the read is due."""
    if review_due.silent_run(landing) < review_due.SILENT_REVIEWS:
        return None
    return Held(why=f"{QUIET}: the read of a conflict's resolution")


def later_held(landing: Landing) -> Held | None:
    """The request goes on, not reviewed, after two silent short reads of a later run's
    output; None while the read is due."""
    if review_due.silent_run(landing) < review_due.SILENT_REVIEWS:
        return None
    return Held(why=f"{QUIET}: the read of a later run's output")


def gone_on(
    landing: Landing,
    left: tuple[str, ...],
    *,
    floor: review_said.Kind | None = None,
    stop: Moment | None = None,
) -> Held | None:
    """The request goes on to the owner, not green: two rounds were used, or two attempts in
    a row were silent, after the one mark of `review_due.since` (the gap round, the owner's
    newest repair at the stop, his repairs at the merge call and the newest stop of the
    server's run of the front for a changed tree or a red run, `stop`). None while another
    review is due."""
    if floor is not None and not any(
        one.kind == floor for one in review_due.rounds(landing)
    ):
        reviews = tuple(one for one in landing.reviews if one.floor == floor)
        landing = replace(landing, reviews=reviews)
    if len(review_due.counted(landing, stop)) >= review_due.ROUNDS:
        joined = ", and ".join(left)
        return Held(why=f"two rounds reviewed it: {joined}")
    if review_due.silent_run(landing, stop) >= review_due.SILENT_REVIEWS:
        return Held(why=f"{QUIET}: the review of the change")
    return None


def filed_since(review: Reviewed, landing: Landing, world: World) -> bool:
    """Whether git proved that the tip now is the review's tip, or the tip a clean rebase
    carried it to (`carry.source`), with only the items Lem filed in this landing after it
    (`World.filed_items_from`): a new run of the checks on those items keeps the cover."""
    start = world.filed_items_from
    if start is None:
        return False
    carried = carry.source(landing, replace(world, tip=start))
    return review.tip in {start, carried}
