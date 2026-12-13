"""Why the merge of a task waits for the task at the front of the merge line
(`merge_front.py`): while another task holds it, no other task merges through Lem, whoever asks.

A module of its own, which imports nothing of `merge_front.py`: the merge's rule (`merge.py`) and
the owner's word on a task behind the front (`app/landing/merge_word.py`) refuse with it. Whether
the task waits behind the holder is the order rule's (`order.held_back`); the words are this
module's.
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.landing import order

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.record import Record

CODE = "front"


def refusal(record: Record, world: World, *, stands: bool = False) -> Refusal | None:
    """Why the merge of this task waits for the task at the front of the merge line; with
    `stands`, the owner's approval of this task stands, and his word needs no repeat."""
    holder = world.front
    slug = record.task.slug
    if not order.held_back(slug, holder):
        return None
    why = (
        f"{holder} holds the front of the merge line: no other task merges until its run "
        "of the checks on the moved base ends and it merges, or it leaves the front: nothing "
        "was merged"
    )
    if not stands:
        fix = f"the merge goes on when that run ends: lem land merge {slug} then"
        return Refusal(CODE, why, fix)
    return Refusal(
        CODE,
        f"{why}; the owner's approval of {slug} stands, and keeps its place in the merge "
        "line by its moment",
        f"nothing to do: Lem lands {slug} after {holder}, with no second approval",
    )
