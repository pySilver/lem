"""The review before a pull request, its findings, and how each was filed (`Reviewed` and
`Filed`)."""

from typing import Literal

import msgspec

from lem.records.base import Frozen, Moment, Sha, TaskPath
from lem.records.red import Proved

# A finding's place against the bar: over it is filed `worth: later`, under it a line of the
# pull request unless Jev reads it over the bar and its run cites a real use, and a cheap one is
# fixed or a line of the pull request.
type BarPlace = Literal["over", "under", "cheap"]


class Finding(Frozen, frozen=True, kw_only=True):
    """One finding: its id (`r2.3` outside the change, `m2.3` a must-fix of it), level, place,
    title, run, place against the bar and why, and the open item that holds it. A must-fix may
    carry the review agent's proposed fix, its risk and the approved criterion that fix would
    change: keys the release before ignores."""

    id: str
    level: Literal["must-fix", "should", "nit"]
    where: str
    title: str
    what: str
    against: BarPlace
    why: str | None = None
    open: str | None = None
    fix: str | None = None
    risk: str | None = None
    changes_criterion: int | None = None


class Named(Frozen, frozen=True, kw_only=True):
    """Why a reviewer ran, stayed out or gave no answer. For a lowered bar, `name` gives the file
    and `why` the review's judgment of the builder's reason. With no `holds` the owner must read
    that reason. An older review can name just the file.
    """

    name: str
    why: str
    holds: bool | None = None
    line: int | None = None
    what: str | None = None
    reason: str | None = None


class Counts(Frozen, frozen=True, kw_only=True):
    """The counts a review agent wrote beside its findings (`prompts/review.md`): must-fix,
    should and nit, and the defects it saw outside the change."""

    must_fix: int = 0
    should: int = 0
    nit: int = 0
    outside: int = 0


class OutOfReach(Frozen, frozen=True, kw_only=True):
    """A test the branch adds for a criterion that reaches no topic and no compatibility rule,
    which the repair deletes (`prompts/review.md`): the criterion's number, the test's file
    (`path`, the key `file`), its name (`test_x`, `Case::test_x`, or `test_x[ID]` for one row of
    a table test); and for a case under two criteria the check of this one inside it (`check`,
    the first line of its statement as the file has it), which the repair removes alone."""

    criterion: int
    path: str = msgspec.field(name="file")
    test: str
    check: str | None = None


class Reviewed(Frozen, frozen=True, kw_only=True):
    """One attempt. Without `bar_listed` an empty list says nothing about the bar, and missing
    `proof` leaves the base verdict unknown. `later_run` tells a short read from a resolution
    under the same `of` so older readers keep both out of rounds. Only deletion of
    `out_of_reach` tests gets that cover (`review_cover.covers`).
    """

    attempt: int
    tip: Sha
    of: Literal["change", "resolution"]
    scope: Literal["resolution", "whole"]
    floor: Literal["read", "round", "full"]
    kind: Literal["read", "round", "full"]
    careful: bool | None = None
    careful_why: str | None = None
    answered: tuple[str, ...] = ()
    silent: tuple[Named, ...] = ()
    ran: tuple[Named, ...] = ()
    left_out: tuple[Named, ...] = ()
    findings: tuple[Finding, ...] = ()
    counts: Counts = Counts()
    must: tuple[Finding, ...] = ()
    to_file: tuple[str, ...] = ()
    review: TaskPath | None = None
    lowered: tuple[Named, ...] = ()
    bar_listed: bool = False
    proof: tuple[Proved, ...] = ()
    later_run: Moment | None = None
    out_of_reach: tuple[OutOfReach, ...] = ()
    at: Moment


class Jev(Frozen, frozen=True, kw_only=True):
    """Jev's word on a finding: its score over the bar, or why it was not asked."""

    score: float | None = None
    not_asked: str | None = None
    at: Moment


class JevRead(Frozen, frozen=True, kw_only=True):
    """One read of Jev that a landing keeps, so that no finding is sent twice, by this run or
    the next (`alike` and `jev` of `landing.json` on `main`): the finding's digest, the item it
    was compared with (None for a read against the bar), Jev's score or why it was not asked,
    and whether the proposal already refused it."""

    key: str
    path: str | None = None
    score: float | None = None
    not_asked: str | None = None
    refused: bool = False
    at: Moment


class Filed(Frozen, frozen=True, kw_only=True):
    """How one finding was filed: an item, the same as an open item, fixed cheaply, or seen; the
    item's path and worth, the older `worth: no` item a new `worth: later` one cites, Jev's
    word, the commit, and for an open item that another open task's branch adds, that task
    (`task`, absent for an item of the own tip; a key the release before ignores)."""

    finding: str
    disposition: Literal["item", "same", "cheap-fixed", "seen"]
    path: str | None = None
    worth: Literal["later", "no"] | None = None
    cites: str | None = None
    jev: Jev | None = None
    commit: Sha | None = None
    line: str | None = None
    task: str | None = None
