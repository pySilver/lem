"""The inputs of the builder of a proposal's explainer page, none of which needs a pull request
(`explainer_round.py`): the landing's round, the base its checks ran on (`checked_base`, which the
owner's last look reads too, `explainer_since.py`), the round's review or the line that the review
gave no usable answer (`model/landing/review.py`), the criteria (the plan in the worktree, or
`criteria.md` of the fast track), the report and the notes of the pull request, which the session
writes before the page (`stages/land.md`, step 6), each where its file is; and on the fast track
the early page's draft of the run of the checks that passed on the tip (`early_draft`,
`model/landing/early_taken.py`), named only when its builder wrote `done` with that run id last:
a draft still in progress, or of another run, is not named, nothing waits for it, and the builder
writes the page whole."""

from pathlib import Path
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.landing import early, early_taken
from lem.records.base import Frozen
from lem.records.landing.record import Landing
from lem.records.record import Record

if TYPE_CHECKING:
    from lem.app.landing.explainer_said import Owed

NO_REVIEW = (
    "no review gave a usable answer in this round: the proposal goes on without one"
)
CRITERIA = "criteria.md"
REPORT = "report.md"
NOTES = "notes.md"


class Given(Frozen, frozen=True, kw_only=True):
    """The task's record, its folder and its worktree."""

    record: Record
    folder: Path
    worktree: Path


def present(path: Path) -> str | None:
    """The path, when a file is there."""
    return str(path) if path.is_file() else None


def criteria_of(given: Given) -> str | None:
    """The criteria the builder reads: the plan in the worktree, or the fast track's file."""
    plan = given.record.task.plan
    if plan is not None:
        return present(given.worktree / plan.path)
    return present(given.folder / CRITERIA)


def landing_round(record: Record) -> int:
    """The landing's round."""
    return (record.landing or Landing()).round


def checked_base(record: Record) -> str | None:
    """The base the landing's checks ran on, None before they ran."""
    checked = (record.landing or Landing()).checked
    return checked.base if checked else None


def early_draft(given: Given, tip: str | None) -> str | None:
    """The folder of the early page's draft of the run of the checks that passed on `tip`, when
    its builder wrote `done` with that run id; None for any other draft and for none."""
    run = early_taken.run_of((given.record.landing or Landing()).checked, tip)
    if run is None:
        return None
    done = given.folder / early.DONE.format(run)
    try:
        finished = done.read_text(encoding="utf-8").strip() == run
    except OSError:
        return None
    return str(given.folder / early.DRAFT.format(run)) if finished else None


def owed(given: Given, said: Owed) -> Owed:
    """`said` with the builder's inputs of the landing of `given`."""
    landing = given.record.landing or Landing()
    newest = landing.reviews[-1] if landing.reviews else None
    answered = newest is not None and bool(newest.answered)
    review = newest.review if newest is not None and answered else None
    return replace(
        said,
        round=landing.round,
        base=checked_base(given.record),
        review=str(given.folder / review) if review else None,
        review_line=None if answered else NO_REVIEW,
        criteria=criteria_of(given),
        report=present(given.folder / REPORT),
        notes=present(given.folder / NOTES),
        early=early_draft(given, said.tip),
    )
