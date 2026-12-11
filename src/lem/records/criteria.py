"""A task's acceptance criteria: each criterion, a change of them with its before and after,
and everything the task knows of them (`criteria.py` on `main`).

The criteria's text is the plan's section, or `criteria.md` on the fast track; the record keeps
what was parsed from it, the approvals, the reads and the change that waits.
"""

from typing import Literal

from lem.records.approvals import Approval, PersonaRead, Rewrite, Size
from lem.records.base import Frozen, Moment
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


class Criteria(Frozen, frozen=True, kw_only=True):
    """What a task knows of its criteria: the size and its reason, the parsed criteria and how
    the change works, the approvals and the newest wait for one, the persona reads, the skip of
    a read, when it was written and which approval of the owner made it count, the change that
    waits and the moment of each change from his notes, the newest run that the tests pass on
    the branch and fail on the base, the newest such run that did not hold (`failed`, a key the
    release before reads past; none in a record of that release), and the newest grilling of
    the criteria against the code before his yes (none when no agent grilled them: the fast
    track, a task of the night, criteria a lead wrote, or no seat that starts on the machine);
    and each persona's rewrite taken before his first yes, in their order, none in a record of
    the release before."""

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
    red: Red | None = None
    failed: Failed | None = None
    grilling: Grilling | None = None
    rewrites: tuple[Rewrite, ...] = ()
