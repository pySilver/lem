"""The owner's repair at the merge call: his answer Repair to the merge agent's call, which one
builder makes and one review round reads (`model/landing/owner_repair.py`).

A repair keeps the tip he asked to repair, his own words of what to repair (none while the
question of what to repair waits for his answer), its moment, the proof of his word as Lem
checked it, and, when its builder ended with no commit, the moment and the builder's reason.
On a question that showed the merge agent's fix, it keeps that fix and his note apart, and his
pick fills his words, so that the release before reads a started repair. Each is a record of
its own in `Landing.repairs`, a key the release before reads past.
"""

from lem.records.base import Frozen, Moment, Sha
from lem.records.owner_word import OwnerWord


class RepairEnded(Frozen, frozen=True, kw_only=True):
    """The end of the builder of his repair with no commit: its moment, and the builder's
    reason."""

    at: Moment
    why: str


class OwnerRepair(Frozen, frozen=True, kw_only=True):
    """One repair of the owner's at the merge call: the tip he asked to repair, his words or
    his pick (`what`, None while the question of what to repair waits), its moment, the proof of
    his word, its end with no commit (`ended`), the merge agent's fix his Repair sends (`fix`),
    and his note beside it (`note`, None for a bare pick)."""

    tip: Sha
    what: str | None = None
    at: Moment
    proof: OwnerWord
    ended: RepairEnded | None = None
    fix: str | None = None
    note: str | None = None
