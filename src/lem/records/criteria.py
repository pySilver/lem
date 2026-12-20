"""A task's acceptance criteria: each criterion, a change of them with its before and after,
and everything the task knows of them (`criteria.py` on `main`).

The criteria's text is the plan's section, or `criteria.md` on the fast track; the record keeps
what was parsed from it, the approvals, the reads and the change that waits.
"""

from typing import Literal

from lem.records.approvals import Approval, PersonaRead, Rewrite, Size
from lem.records.base import Frozen, Moment, Sha
from lem.records.criterion import Criterion
from lem.records.grilling import Grilling
from lem.records.red import Failed, Red


class Pair(Frozen, frozen=True, kw_only=True):
    """One criterion's change: changed, removed or added, with its sides as the owner saw
    them."""

    change: Literal["changed", "removed", "added"]
    before: Criterion | None = None
    after: Criterion | None = None


class Change(Frozen, frozen=True, kw_only=True):
    """The owner's change of the criteria: the text he answered, his words, the pairs, and the
    digests before and after. Only the newest is kept whole; `Criteria.changed` keeps the moment
    of each."""

    at: Moment
    text: str
    words: str
    pairs: tuple[Pair, ...] = ()
    before: str
    after: str | None = None


class Waited(Frozen, frozen=True, kw_only=True):
    """The criteria's wait for the owner's yes (`criteria_waited` on `main`): when it began, and
    the approval that ended it, by its number, once one did."""

    since: Moment
    ended_by: int | None = None


class Protected(Frozen, frozen=True, kw_only=True):
    """The committed tests selected for an approval, independent of later plan edits."""

    tip: Sha
    approval: int
    paths: tuple[str, ...]
    selection: str


class Criteria(Frozen, frozen=True, kw_only=True):
    """The parsed criteria with their reads, changes and approvals. The owner's approval tells
    which skip counts. Keep both the newest proof on branch and base and the newest run that
    failed it. A record without `failed` or the personas' rewrites reads with neither.
    """

    size: Size | None = None
    why: str | None = None
    criteria: tuple[Criterion, ...] = ()
    how: str | None = None
    digest: str | None = None
    approvals: tuple[Approval, ...] = ()
    waited: Waited | None = None
    reads: tuple[PersonaRead, ...] = ()
    skip: Literal["asked", "yes", "no"] | None = None
    skip_at: Moment | None = None
    skip_approval: int | None = None
    change: Change | None = None
    changed: tuple[Moment, ...] = ()
    protected: Protected | None = None
    red: Red | None = None
    failed: Failed | None = None
    grilling: Grilling | None = None
    rewrites: tuple[Rewrite, ...] = ()
