"""The early read a review after the checks takes (`early` of the review's brief,
`review_brief.py`): the early read's answer of the run of the checks that passed on the tip now,
with that run's tip and base, or None when its early work counts for nothing
(`model/landing/early_taken.py`).

It reads the run's folder, `early/RUN/` of the task's folder (`model/landing/early.py`): each
early read's brief that `lem land early` published there (`read-DIGEST.json`) and the early read's
answer (`review.json`). A file that is not there or that does not decode as its form is no early
work: the review then reads the whole change after the checks, as it does with no early read.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.model.landing import early, early_taken
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.frame import Context
    from lem.model.landing.review_said import Kind

# The early read's briefs in the run's folder, by their digest (`early_brief.named`).
BRIEFS = "read-*.json"


def taken(
    context: Context, *, of_change: bool, floor: Kind
) -> early_taken.Early | None:
    """The early read the review that is due takes, or None: a review of the change or not
    (`of_change`), of the next attempt, with the floor `floor`."""
    landing = context.record.landing or Landing()
    checked = landing.checked
    run = early_taken.run_of(checked, context.world.tip)
    if checked is None or run is None:
        return None
    asked = early_taken.Asked(
        of_change=of_change, attempt=len(landing.reviews) + 1, floor=floor
    )
    if not early_taken.counts(checked, asked, *read_of(context.folder, run)):
        return None
    return early_taken.Early(
        answer=str(context.folder / early.ANSWER.format(run)),
        run=run,
        tip=checked.tip,
        base=checked.base,
    )


def read_of(
    folder: Path, run: str
) -> tuple[tuple[early_taken.Begun, ...], early_taken.Answer | None]:
    """Each early read's brief of the run `run` in the task's folder `folder`, and its
    answer."""
    briefs = sorted((folder / early.FOLDER.format(run)).glob(BRIEFS))
    begun = (decoded(path, early_taken.Begun) for path in briefs)
    answer = decoded(folder / early.ANSWER.format(run), early_taken.Answer)
    return tuple(one for one in begun if one is not None), answer


def decoded[Form: msgspec.Struct](path: Path, form: type[Form]) -> Form | None:
    """The file at `path` in `form`, or None when it is not there or does not decode."""
    try:
        return msgspec.json.decode(path.read_bytes(), type=form)
    except OSError, msgspec.DecodeError:
        return None
