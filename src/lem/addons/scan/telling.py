"""`lem scan tell`: after the reviewers, the verdicts of the scan's proposals into the report, at
most one message of the scan's review in Lem's home folder, and the end of the claim
(`docs/plans/2026-12-14-scan-review-in-lem-home.md`, task 3; decisions 5 to 7).

Each ended run that filed a proposal and whose told file has no receipt gets the reviewer's
verdicts read again into its record and its report, as before. Then the one send of the scan's
review (`sending.py`): a `pending` entry again as it is; with an explainer page, the review that
`lem scan review` chose; with no page, the withdrawal when it is due; else nothing. Each message
carries the told files of the runs that may go (`home_carried.py`); no run sends a message of its
own.

The claim ends after the tell, also when the Inbox did not take the message, so a scan that cannot
tell blocks no other; but not after a tell that sends the agent back to `lem scan review` or to its
page (decision 6): a `pending` entry that went again (`again`), which the agent follows with
`lem scan review` and the tell again, and the refusals `review-set-aside`, `review-left-out`,
`review-explainer-names`, `review-explainer-gone`, `review-explainer` (no page while a review is
due), `review-not-chosen` (a page with no chosen review) and `review-pending` (a page while an
entry waits), which `lem scan review`, a new page or the tell with no page, then the tell again,
answer in the same run, since `lem scan review` needs the claim.
"""

from typing import TYPE_CHECKING, Final

import msgspec

from lem.addons.scan import claims, history, past, saving, told, verdicts
from lem.addons.scan.sending import Telling, told_home
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.ports.plannotator import Inbox
    from lem.records.base import Moment
    from lem.records.scan_runs import Run

# The refusals of a tell after which the scan's claim stays: each sends the agent back to
# `lem scan review`, to its page or to the tell, in the same run.
KEEPS: Final = frozenset(
    (
        "review-set-aside",
        "review-left-out",
        "review-explainer-names",
        "review-explainer-gone",
        "review-explainer",
        "review-not-chosen",
        "review-pending",
    )
)


def untold(folder: Path) -> tuple[Run, ...]:
    """The ended runs that filed a proposal and whose told file has no receipt."""
    runs = (run for _, run in past.ended_runs(history.kept(folder)))
    return tuple(
        run for run in runs if told.filed_of(run) and not received(folder, run)
    )


def received(folder: Path, run: Run) -> bool:
    """Whether the run's told file has its receipt."""
    return told.path_of(folder, run).with_suffix(".json").is_file()


def judged(folder: Path, run: Run) -> Run:
    """The run with the verdicts read now, written into its record and its report."""
    done = msgspec.structs.replace(run, verdicts=verdicts.verdicts_of(run))
    saving.saved(folder, done)
    return done


def judged_all(folder: Path) -> tuple[Run, ...]:
    """Each run of the scan's folder `folder` with no receipt, its verdicts read now."""
    return tuple(judged(folder, run) for run in untold(folder))


def told_runs(
    home: Path,
    caller: str | None,
    bind: Callable[[], Inbox],
    now: Moment,
    explainer: str | None = None,
) -> Telling:
    """Read the verdicts of the scan's runs, send the one message the scan's review owes the
    owner's Inbox, the review with its page `explainer` when one is given, then end the claim
    of the session `caller`, unless the tell sends the agent back to `lem scan review`, to its
    page or to the tell."""
    folder = claims.folder_of(home)
    claims.held_by(folder, caller)
    try:
        done = told_home(home, judged_all(folder), bind, now, explainer)
    except Refusal as refusal:
        if refusal.code not in KEEPS:
            claims.ended(folder)
        raise
    if done.again:
        return msgspec.structs.replace(done, ended=False)
    claims.ended(folder)
    return done
