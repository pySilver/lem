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
    """One read of the criteria by the personas: who ran it, how many were asked and answered,
    the families that answered, the silent, the criteria read, flagged and split, and how many
    changes from the owner's notes `Criteria.changed` held when it ended, so that a change and
    a read keep their order also in the same second. A read with no answer, a flag or a split
    keeps the criteria for the owner.

    `flagged_on` and `split_on` name the criteria flagged and those the families answered
    differently, by their numbers, so that the criteria's ask can ask a card for each
    (`model/asks/criteria_cards.py`). Both are empty in a read of the release before, which
    kept only the counts."""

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
