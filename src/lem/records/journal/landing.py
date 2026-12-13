"""The journal's entries of a landing (`landing.md` I): the review rounds, the careful call
missed, the reasons a pull request is not green, and the waits and end of the checks and the
merge, each written on a change, not on every look."""

from typing import Literal

from lem.records.base import Frozen, Moment, Sha, Slug, Tagged, TaskPath
from lem.records.landing.review import Reviewed


class ReviewRound(Tagged, tag="review-round", frozen=True, kw_only=True):
    """A review attempt was recorded."""

    at: Moment
    review: Reviewed


class CarefulMissed(Tagged, tag="careful-missed", frozen=True, kw_only=True):
    """A review of the fast track made the careful call the shape missed."""

    at: Moment
    round: int
    why: str


class NotGreen(Tagged, tag="not-green", frozen=True, kw_only=True):
    """`propose` found the pull request not green, for these reasons."""

    at: Moment
    tip: Sha
    reasons: tuple[str, ...]


class CheckWait(Tagged, tag="check-wait", frozen=True, kw_only=True):
    """The checks wait: for a place of the machine, or behind another run at a place in the
    line, with that run's repository when it is not this one, why it goes first, the
    repositories whose state did not read, and the line for the owner (`land.wait_for_load` on
    `main`). Written on each change of reason or place. The machine's `places` are written when
    it counts them; a wait for a place writes the `held` ones too, and keeps the reason "load",
    with the load at the look and `start_below` 0, which the release before reads as a wait for
    a free place. A wait of the running checks for the serial lock, while their place is lent,
    is `serial` "wait", and its end `serial` "end" (`checks_lend.py`), each in the same form.
    Lem 0.4.30 and older also wrote a wait for the load to fall under `start_below` (the reason
    "load" with no `held`), and a landing's wait for its turn to start, a minute after the
    landing of `after` started, with the whole seconds until the next start (the reason "after",
    `starts_in`); this release reads and shows both and writes neither (`test` marks a test run
    of a wait of that time). The load decides no start."""

    at: Moment
    reason: Literal["load", "behind", "after"]
    load: float | None = None
    start_below: float | None = None
    behind: Slug | None = None
    position: int | None = None
    after: Slug | None = None
    behind_repo: str | None = None
    why: Literal["landing", "wanted", "longer", "first"] | None = None
    unread: tuple[str, ...] = ()
    say: str | None = None
    run: str | None = None
    test: bool = False
    places: int | None = None
    held: int | None = None
    serial: Literal["wait", "end"] | None = None
    starts_in: int | None = None


class CommandEnd(Frozen, frozen=True, kw_only=True):
    """One command's end in a check run: its name, whether it passed, its last line, the file
    of its whole output in the task's folder, which an end written before Lem kept it does not
    have, and its exit, which an end of Lem 0.4.32 or before does not have."""

    name: str
    passed: bool
    last: str
    output: TaskPath | None = None
    exit: int | None = None


class CheckEnd(Tagged, tag="check-end", frozen=True, kw_only=True):
    """The checks ended: the outcome, the line for the owner, each command, how long the run
    took, the tip it ran on, the commit of the run of the criteria's tests on record that it
    took (`gate.end` on `main`), what the checks refused in the owner's words
    (`Verdict.refused`), and the run id of the checks' step lock that the run held, the one
    `Checked.run` holds, by which the run on record is this end's
    (`model/landing/checks_result.py`). An end of Lem 0.4.32 or before has neither of the two
    last."""

    at: Moment
    outcome: Literal["passed", "red", "refused", "stopped"]
    say: str
    commands: tuple[CommandEnd, ...] = ()
    seconds: int | None = None
    tip: Sha | None = None
    taken: Sha | None = None
    refused: str | None = None
    run: str | None = None


class MergeWait(Tagged, tag="merge-wait", frozen=True, kw_only=True):
    """The merge waits for another task's merge, which holds the merge lock."""

    at: Moment
    behind: Slug | None = None
