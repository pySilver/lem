"""The review before a pull request, its findings, and how each was filed (`landing.md` A,
`Reviewed` and `Filed`)."""

from typing import Literal

import msgspec

from lem.records.base import Frozen, Moment, Sha, TaskPath
from lem.records.red import Proved

# A finding's place against the bar: over it is filed `worth: later`, under it a line of the
# pull request unless Jev reads it over the bar, and a cheap one is fixed or a line of the pull
# request.
type BarPlace = Literal["over", "under", "cheap"]


class Finding(Frozen, frozen=True, kw_only=True):
    """One finding: its id (`r2.3` for a defect outside the change, `m2.3` for a must-fix of
    it), level, place, title, the run that shows it, its place against the bar and why, and the
    open backlog item that already holds it."""

    id: str
    level: Literal["must-fix", "should", "nit"]
    where: str
    title: str
    what: str
    against: BarPlace
    why: str | None = None
    open: str | None = None


class Named(Frozen, frozen=True, kw_only=True):
    """A reviewer by its name, and why it ran, was left out or was silent; or a lowered bar
    the review found: its file (`name`), the review's sentence on the builder's reason (`why`),
    whether that reason holds (`holds`; None in a word that gave none, which leaves the reason
    the owner's to read), and, beside them, its line, what it is and the reason the review
    found (`line`, `what`, `reason`: keys Lem 0.4.17 reads past, and none in a review of that
    release, whose list held only the files its checks found)."""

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
    """One review attempt, as `read --record` took it: the tip, what it read (the change or a
    conflict's resolution, its scope), the floor and kind, the careful call and why (None for a
    silent attempt, which made none, as `land.cmd_read` on `main` records it), who answered and
    who was silent, the findings, the counts the agent wrote, which go to `file`, each must-fix
    of the change with its place, its title and what the review found (`must`, one for each
    must-fix it counts, a key Lem 0.4.27 reads past; none in a review of that release, which
    has the count alone), each lowered bar the review found, with whether the builder's
    reason holds (`lowered`, which `model/landing/bar.py` reads; empty when it found none), and
    whether it judged the bar (`bar_listed`: true in an answered review of this release, a key
    Lem 0.4.17 reads past; none in a review of that release, whose list held only the files its
    checks found, so that its empty list says nothing); and its verdict on each test's failure
    on the base (`proof`, a key the release before reads past; none in a review of that release,
    which leaves each test's verdict unknown); for the short read of a later run of the
    criteria's tests on a tip where one failed after the review before it, the moment of the run
    whose branch output it read (`later_run`, `Red.at`; a key the release before reads past);
    and each test the branch adds out of reach of the topics and the compatibility rule
    (`out_of_reach`, a key the release before reads past; none in a review of that release),
    whose deletion alone this review covers (`review_cover.covers`).

    The short read of a later run is kept apart from the rounds as the read of a resolution
    is, so it is written `of: resolution`, a value the release before reads, and `later_run`
    tells the two apart; a later release may give it a value of `of` of its own."""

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
