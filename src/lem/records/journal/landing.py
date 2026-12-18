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
    """Write each change of reason or place. `held` under `load` means a wait for a free place, so
    older readers understand it. `serial` marks the wait and its end while the run lends its
    place. Read old `after` and load thresholds for display only. Load decides no start.
    """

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
    """The outcome, commands, tip and criteria run the checks took.
    `model/landing/checks_result.py` matches this end to `Checked.run` by the step lock's run
    id. An end through Lem 0.4.32 lacks that id and the refusal in the owner's words.
    """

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
