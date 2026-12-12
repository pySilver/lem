"""The lines Lem gives the builder of a proposal's merge page, in one file of the drafts' folder,
`explainer-draft/TIP-lines.md` (`docs/plans/2026-12-09-second-look-opens-with-what-changed.md`,
criteria 1 and 2), in the order the page tells them
(`docs/plans/2026-12-12-explainers-for-criteria-and-merge-only.md`, criterion 9):

- the verdict, in plain words with no Markdown mark, since the check reads the page as a person
  sees it (`model/landing/page_seen.py`): `Green.`, or `Not green:` and then each reason on a
  line of its own, in the order the pull request tells them (`verdict_lines`);
- the checks of the landing on record, in one line of Lem's own words that holds no command and
  no output line, since the picture of the page is public (`checks_line`);
- each criterion with what proves it: its tests with what the check and the review gave, or why it
  has none, as the pull request writes them (`pr_criteria.criterion_lines`);
- each decision of the record that the owner did not take, by its line in the pull request
  (`pr_decisions.taken_lines`), with `branch.one_lab` as the settings give it, which the proposal
  takes (`app/landing/world.py`), since no proposal is there yet;
- each stop of the breaker and each decision the owner took, by its line in the pull request
  (`his_lines`), each with who took it;
- what keeps the pull request from green: the reasons `propose` puts first (`explainer_open.py`).

`lem land explainer` writes the file whenever a page is owed, before it asks whether the page of
the tip proposed before stands and before it names a builder (`explainer_round.py`), so it says
the record of that moment; `--made`, and the copy of a page that stands, keep it beside the page
(`explainer_kept.py`). `lem land explainer --made` reads the record again and keeps no page
whose drafts leave out the verdict line, a line of a reason, the checks line or the line of a
decision taken for the owner (`explainer_held.py`).
"""

from typing import TYPE_CHECKING

from lem.app.landing import explainer_made, pr_criteria, pr_decisions, pr_head, world
from lem.kernel import files
from lem.model.landing import page_seen
from lem.records.decisions import Breaker, Taken

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.model.decisions.experts import OneLab
    from lem.records.landing.checks import Checked
    from lem.records.record import Record
    from lem.records.task import Task
    from lem.store.places import Workspace

NAME = "{0}-lines.md"
TITLE = "# What Lem gives the merge page of {0}"
VERDICT = "## The verdict, word for word"
CHECKS = "## The checks, word for word"
CRITERIA = "## Each criterion and what proves it"
DECISIONS = "## Each decision taken for the owner"
HIS = "## Each decision the owner took"
OPEN = "## What keeps the pull request from green"
NONE = "none"
GREEN = "nothing: the pull request is green"
# The verdict's first line, green or not.
IS_GREEN = "Green."
NOT_GREEN = "Not green:"
# The checks line, in Lem's own words: none on record, each command passed, or which failed.
NO_CHECKS = "Checks: none on record"
PASSED = "Checks: {0} passed"
RAN = "Checks: {0} ran"
FAILED = "command {0} failed with exit {1}"

# What reads the reasons that keep the pull request from green, called only when the file is
# written or the drafts are checked (`explainer_open.reasons`).
type Open = Callable[[], tuple[str, ...]]


def one_lab_of(workspace: Workspace) -> OneLab:
    """The settings' `branch.one_lab`, as the proposal takes it (`world.rules`)."""
    return world.rules(workspace).one_lab


def path_of(folder: Path, tip: str) -> Path:
    """The file of the lines Lem gives the page of `tip` in the task's folder `folder`."""
    return folder / explainer_made.DRAFTS / NAME.format(tip)


def verdict_lines(reasons: tuple[str, ...]) -> tuple[str, ...]:
    """The verdict of the page, each line held word for word: `Green.` with no reason, else
    `Not green:` and then each reason of `reasons` on a line of its own, in the order of the
    pull request's verdict (`pr_head.ordered`), with no backtick and its runs of white space
    made one space (`page_seen.flat`)."""
    if not reasons:
        return (IS_GREEN,)
    return (NOT_GREEN, *map(page_seen.flat, pr_head.ordered(reasons)))


def counted(count: int) -> str:
    """`count` commands, in words."""
    return "1 command" if count == 1 else f"{count} commands"


def checks_line(checked: Checked | None) -> str:
    """The checks of `checked`, in one line held word for word, with no command and no output
    line: none on record, how many commands ran and that each passed, or how many ran and each
    one that failed, by its place in the order they ran, with its exit."""
    outcomes = checked.outcomes if checked else ()
    if not outcomes:
        return NO_CHECKS
    ran = counted(len(outcomes))
    failed = tuple(
        FAILED.format(place, found.exit)
        for place, found in enumerate(outcomes, start=1)
        if not found.passed
    )
    if not failed:
        return PASSED.format(ran)
    return "; ".join((RAN.format(ran), *failed))


def checks_of(record: Record) -> str:
    """The checks line (`checks_line`) of the landing's checks on record of `record`."""
    landing = record.landing
    return checks_line(landing.checked if landing else None)


def his_lines(task: Task, one_lab: OneLab) -> tuple[str, ...]:
    """Each stop of the breaker, then each decision the owner took, each by its line in the
    pull request with `one_lab`, as its fold "Decided with the owner" holds them
    (`pr_folds.blocks`)."""
    stops = tuple(
        pr_decisions.breaker_line(task, found)
        for found in task.decisions
        if isinstance(found, Breaker)
    )
    his = tuple(
        pr_decisions.line_of(found, one_lab)
        for found in task.decisions
        if isinstance(found, Taken) and found.by == "owner"
    )
    return (*stops, *his)


def text_of(record: Record, one_lab: OneLab, reasons: tuple[str, ...]) -> str:
    """The lines of the page of the task of `record`: the verdict and the checks, its criteria,
    the decisions taken for the owner and those he took, with `one_lab`, and `reasons`, what
    keeps the pull request from green."""
    criteria = tuple(
        line
        for found in record.task.criteria.criteria
        for line in pr_criteria.criterion_lines(record, found)
    )
    decisions = pr_decisions.taken_lines(record.task, one_lab)
    his = his_lines(record.task, one_lab)
    kept = tuple(f"- {reason}" for reason in reasons)
    shown = (
        TITLE.format(record.task.slug),
        "",
        VERDICT,
        "",
        *verdict_lines(reasons),
        "",
        CHECKS,
        "",
        checks_of(record),
        "",
        CRITERIA,
        "",
        *(criteria or (NONE,)),
        "",
        DECISIONS,
        "",
        *(decisions or (NONE,)),
        "",
        HIS,
        "",
        *(his or (NONE,)),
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
