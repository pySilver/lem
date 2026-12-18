"""The criteria as approved, and the personas' read of them (`criteria.py` on `main`)."""

from typing import Literal

from lem.records.base import Frozen, Moment
from lem.records.criterion import Criterion

type Size = Literal["full", "small"]
# owner: his yes; lem: the fast track in his name; read: the lead after a clean persona read;
# alone: a night task.
type ApprovedBy = Literal["owner", "lem", "read", "alone"]


class Approval(Frozen, frozen=True, kw_only=True):
    """One approval: its number, who gave it, the size and its reason, the criteria it approved
    and their digest (their sentences and steps, `state.whole` on `main`), the approval it
    replaces, and the load part it approved (none when the approved text has no load part, as
    on the fast track)."""

    number: int
    at: Moment
    by: ApprovedBy
    size: Size
    why: str
    digest: str
    criteria: tuple[Criterion, ...]
    how: str | None = None
    replaces: int | None = None
    load: str | None = None


class Silent(Frozen, frozen=True, kw_only=True):
    """A persona that gave no answer, `PERSONA, FAMILY`, and why."""

    name: str
    why: str


class PersonaRead(Frozen, frozen=True, kw_only=True):
    """One read by the personas. The count of `Criteria.changed` orders a read and a change even in
    the same second. Silence, a flag or a split keeps the criteria for the owner. `flagged_on`
    and `split_on` tell `model/asks/criteria_cards.py` which cards to ask for. Older reads kept
    only counts.
    """

    by: Literal["lem", "lead"]
    started: Moment
    ended: Moment | None = None
    asked: int = 0
    answered: int = 0
    families: tuple[str, ...] = ()
    silent: tuple[Silent, ...] = ()
    criteria: int = 0
    flagged: int = 0
    split: bool = False
    digest: str | None = None
    changes: int = 0
    flagged_on: tuple[int, ...] = ()
    split_on: tuple[int, ...] = ()


class Rewrite(Frozen, frozen=True, kw_only=True):
    """A persona's rewrite of a criterion's sentence that keeps its rule, taken while the
    criteria wait for the owner's first yes after a read (`lem criteria rewrite`): the
    criterion's number, its sentence before and after, the persona who gave it, and when it
    was taken. The read stays the read of the rewritten text, and his page shows the sentence
    marked as changed with the one before under it (`model/criteria/rewrites.py`)."""

    number: int
    was: str
    now: str
    by: str
    at: Moment
