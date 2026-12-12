"""Whether the briefs after the checks take a fast task's early work (`model/landing/early.py`):
the early read's answer in the review's brief (`app/landing/review_early.py`), and the early
page's draft in the explainer's builder's paths (`app/landing/explainer_inputs.py`).

The early work counts only for the run of the checks it began with: the run on record passed, its
`run` is the run id of the early work's folder, and its tip is the tip the brief is of. A red,
stopped or refused run, a run again on the same tip, a moved tip, and a run on record in the form
of the release before, with no `run`, each give no run, so the early work of the run before counts
for nothing (criteria 3 and 4 of the plan of 2026-12-12, first-read-starts-with-the-checks).

The early read's answer counts too only when four things hold: the review that is due is a review
of the change (no read of a resolution, and no short read of a later run, which reads no diff);
its attempt is the one the early read's brief named, so that the early work serves one attempt
only; its floor is no higher than that brief's, which the owner's careful word during the checks
raises; and some source answered the early read. Each brief of the run names the run's tip and
base, and the answer names the tip it read.
"""

from typing import TYPE_CHECKING

from lem.model.landing.review_cover import KINDS
from lem.model.landing.review_said import Kind
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.records.landing.checks import Checked


class Begun(Frozen, frozen=True, kw_only=True):
    """What a review after the checks reads of an early read's brief (`early_brief.Read`): the
    run, its tip and base, and the attempt and the floor of the review it read for."""

    run: str
    tip: str
    base: str
    attempt: int
    floor: Kind


class Answer(Frozen, frozen=True, kw_only=True):
    """What a review after the checks reads of the early read's answer: the run that marks it
    (`early`), the tip it read, and each source that answered."""

    early: str
    tip: str | None = None
    answered: tuple[str, ...] = ()


class Asked(Frozen, frozen=True, kw_only=True):
    """The review that is due after the checks: whether it is a review of the change, its
    attempt, and its floor."""

    of_change: bool
    attempt: int
    floor: Kind


class Early(Frozen, frozen=True, kw_only=True):
    """The early read the review after the checks takes: the path of its answer, its run, and
    the tip and the base that run of the checks ran on."""

    answer: str
    run: str
    tip: str
    base: str


def run_of(checked: Checked | None, tip: str | None) -> str | None:
    """The run id of the run of the checks on record when it passed on `tip`, whose early work
    then counts; None for any other run, and for a run of the release before, which wrote no
    `run`."""
    if checked is None or checked.outcome != "passed" or checked.run is None:
        return None
    return checked.run if checked.tip == tip else None


def counts(
    checked: Checked, asked: Asked, begun: tuple[Begun, ...], answer: Answer | None
) -> bool:
    """Whether the early read of the passed run `checked`, with the briefs `begun` of its run
    and its `answer`, stands for the review `asked` that is due: each brief of the run names that
    run, its tip and base, the attempt due and a floor no lower than the one due, and the answer
    marks that run, read its tip and has a source."""
    if not asked.of_change or not begun or answer is None:
        return False
    least = KINDS.index(asked.floor)
    briefs_hold = all(
        (one.run, one.tip, one.base, one.attempt)
        == (checked.run, checked.tip, checked.base, asked.attempt)
        and KINDS.index(one.floor) >= least
        for one in begun
    )
    read = (answer.early, answer.tip) == (checked.run, checked.tip)
    return briefs_hold and read and bool(answer.answered)
