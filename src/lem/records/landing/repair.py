"""The owner's repair at the merge call: his answer Repair to the merge agent's call, which one
builder makes and one review round reads (`model/landing/owner_repair.py`;
`docs/plans/2026-12-14-owner-repair-at-the-merge-gets-its-review.md`, task 1).

A repair keeps the tip he asked to repair, his own words of what to repair (none while the
question of what to repair waits for his answer), its moment, the proof of his word as Lem checked
it, and, when its builder ended with no commit, the moment and the builder's reason. Each is a
record of its own in `Landing.repairs`, a key the release before reads past.
"""

from lem.records.base import Frozen, Moment, Sha
from lem.records.owner_word import OwnerWord


class RepairEnded(Frozen, frozen=True, kw_only=True):
    """The end of the builder of his repair with no commit: its moment, and the builder's
    reason."""

    at: Moment
    why: str


class OwnerRepair(Frozen, frozen=True, kw_only=True):
    """One repair of the owner's at the merge call: the tip he asked to repair, his words of
    what to repair (`what`, None while the question of what to repair waits), its moment, the
    proof of his word, and its end with no commit (`ended`, None while it waits or its builder
    works, and after a commit, which moves the tip)."""

    tip: Sha
    what: str | None = None
    at: Moment
    proof: OwnerWord
    ended: RepairEnded | None = None
