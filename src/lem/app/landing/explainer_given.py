"""The lines Lem gives the builder of a proposal's merge page, in one file of the drafts' folder,
`explainer-draft/TIP-lines.md` (`docs/plans/2026-12-09-second-look-opens-with-what-changed.md`,
criteria 1 and 2), in the order the page tells them:

- each criterion with what proves it: its tests with what the check and the review gave, or why it
  has none, as the pull request writes them (`pr_criteria.criterion_lines`);
- each decision of the record that the owner did not take, by its line in the pull request
  (`pr_decisions.taken_lines`), with `branch.one_lab` as the settings give it, which the proposal
  takes (`app/landing/world.py`), since no proposal is there yet;
- what keeps the pull request from green: the reasons `propose` puts first (`explainer_open.py`).

`lem land explainer` writes the file when it names the builder (`explainer_round.py`), so it says
the record of that moment. `lem land explainer --made` reads the record again and keeps no page
whose drafts leave out the line of a decision taken for the owner (`explainer_held.py`).
"""

from typing import TYPE_CHECKING

from lem.app.landing import explainer_made, pr_criteria, pr_decisions, world
from lem.kernel import files

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.model.decisions.experts import OneLab
    from lem.records.record import Record
    from lem.store.places import Workspace

NAME = "{0}-lines.md"
TITLE = "# What Lem gives the merge page of {0}"
CRITERIA = "## Each criterion and what proves it"
DECISIONS = "## Each decision taken for the owner"
OPEN = "## What keeps the pull request from green"
NONE = "none"
GREEN = "nothing: the pull request is green"

# What reads the reasons that keep the pull request from green, called only when the file is
# written (`explainer_open.reasons`).
type Open = Callable[[], tuple[str, ...]]


def one_lab_of(workspace: Workspace) -> OneLab:
    """The settings' `branch.one_lab`, as the proposal takes it (`world.rules`)."""
    return world.rules(workspace).one_lab


def path_of(folder: Path, tip: str) -> Path:
    """The file of the lines Lem gives the page of `tip` in the task's folder `folder`."""
    return folder / explainer_made.DRAFTS / NAME.format(tip)


def text_of(record: Record, one_lab: OneLab, reasons: tuple[str, ...]) -> str:
    """The lines of the page of the task of `record`: its criteria, the decisions taken for
    the owner with `one_lab`, and `reasons`, what keeps the pull request from green."""
    criteria = tuple(
        line
        for found in record.task.criteria.criteria
        for line in pr_criteria.criterion_lines(record, found)
    )
    decisions = pr_decisions.taken_lines(record.task, one_lab)
    kept = tuple(f"- {reason}" for reason in reasons)
    shown = (
        TITLE.format(record.task.slug),
        "",
        CRITERIA,
        "",
        *(criteria or (NONE,)),
        "",
        DECISIONS,
        "",
        *(decisions or (NONE,)),
        "",
        OPEN,
        "",
        *(kept or (GREEN,)),
    )
    return "\n".join((*shown, ""))


def written(path: Path, text: str) -> None:
    """Write `text` as the file `path`, whole."""
    path.parent.mkdir(parents=True, exist_ok=True)
    files.write_whole(path, text.encode("utf-8"))
