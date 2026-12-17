"""Whether the briefs after the checks take a fast task's early work (`model/landing/early.py`):
the early read's answer in the review's brief (`app/landing/review_early.py`), and the early
page's draft in the explainer's builder's paths (`app/landing/explainer_inputs.py`).

The early work counts only for the run of the checks it began with: the run on record passed, its
`run` is the run id of the early work's folder, and its tip is the tip the brief is of. A red,
stopped or refused run, a run again on the same tip, a moved tip, and a run on record in the form
of the release before, with no `run`, each give no run, so the early work of the run before counts
for nothing (criteria 3 and 4 of the plan of 2026-12-12, first-read-starts-with-the-checks).

Each early brief of the run must describe the same review that is due now. The base of the
checks identifies the run. The merge base of the change starts the range the reviewer read.
"""

from typing import TYPE_CHECKING

from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.records.landing.checks import Checked


class Inputs(Frozen, frozen=True, kw_only=True):
    """What the early reviewer read and the topics it judged the change against."""

    range: str
    topics: tuple[str, ...] = ()


class Begun(Frozen, frozen=True, kw_only=True):
    """The fields of an early brief that must match the review of the change now."""

    task: str
    small: bool
    run: str
    tip: str
    base: str
    attempt: int
    floor: str
    inputs: Inputs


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


def counts(asked: Begun, begun: tuple[Begun, ...]) -> bool:
    """The answer names the run, not a particular brief. Every brief must agree."""
    return bool(begun) and all(one == asked for one in begun)
