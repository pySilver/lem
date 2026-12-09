"""The part of a run's told file (`told.py`) that names each repository the run could not read:
each checkout of the list whose folder is gone or whose state folder does not read, and each one
the run read but not whole, each with why. It is there also for a repository where the run filed
no proposal, so that no repository drops out of the owner's view without a word; a run that
filed no proposal still sends nothing (`telling.py`).
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from lem.records.scan_runs import Run

HEADING = "## Repositories the scan could not read"


def part_of(run: Run) -> tuple[str, ...]:
    """The part that names each repository `run` could not read, or not whole, with why; none
    when it read each whole."""
    gone = (f"- `{one.path}`: {one.why}." for one in run.not_read)
    partly = (
        f"- `{one.path}`: not read whole, {one.why}."
        for one in run.checkouts
        if not one.whole
    )
    lines = (*gone, *partly)
    if not lines:
        return ()
    return ("\n".join((HEADING, "", *lines)),)
