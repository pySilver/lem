"""`lem land explainer`: the form the task's landing takes. While the landing prepares, the page
is the step `explainer` of the proposal of the worktree's tip (`explainer_end.py`); on a pull
request that is open, the page of the newest read that calls the owner (`explainer_page.py`), the
form of a pull request that Lem 0.4.26 opened.
"""

from typing import TYPE_CHECKING

from lem.app.landing import explainer_end, explainer_page
from lem.model.landing import phases
from lem.records.landing.record import Landing
from lem.store import places, tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.kernel.envelope import Envelope
    from lem.records.record import Record


def prepares(record: Record) -> bool:
    """Whether the task's landing prepares a proposal: its page is the step `explainer`."""
    landing = record.landing or Landing()
    return phases.settled(record) is None and landing.phase == "preparing"


def run(
    folder: Path, slug: str, given: explainer_page.Ended | None, given_round: int | None
) -> Envelope:
    """`lem land explainer SLUG`, and with `--tip` the builder's end, in the form of the task's
    landing now."""
    workspace = places.workspace(folder)
    record = tasks.read(workspace.state, slug)
    if prepares(record):
        return explainer_end.run(workspace, record, given, given_round)
    return explainer_page.run(folder, slug, given)
