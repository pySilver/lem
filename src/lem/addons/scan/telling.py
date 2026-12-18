"""`lem scan tell`: after the reviewers, the verdicts of the scan's proposals into the report, at
most one message of the scan's review in Lem's home folder, then the claim kept, marked waiting or
ended.

Each ended run that filed a proposal and whose told file has no receipt gets the reviewer's
verdicts read again into its record and its report. Then the one send of the scan's review
(`sending.py`): a `pending` entry again as it is; with an explainer page, the review that `lem scan
review` chose; with no page, the withdrawal when it is due; else nothing. Each message carries the
told files of the runs that may go (`home_carried.py`); no run sends a message of its own.

A review that went, also as a `pending` entry again, marks the claim waiting, so that the session
reads the owner's reply with `lem scan review`; a tell that sends nothing keeps a claim that waits.
A `pending` entry that went again keeps the claim, and so do the refusals of `KEEPS`, which the
same run answers. A withdrawal, nothing from a claim that does not wait, or any other refusal (the
Inbox did not take the message too) ends it, so that a scan that cannot tell blocks no other.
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
    from lem.records.scan_claim import Claim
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
    owner's Inbox, the review with its page `explainer` when one is given, then keep, mark
    waiting or end the claim of the session `caller` (`kept`)."""
    folder = claims.folder_of(home)
    claim = claims.held_by(folder, caller)
    try:
        done = told_home(home, judged_all(folder), bind, now, explainer)
    except Refusal as refusal:
        if refusal.code not in KEEPS:
            claims.ended(folder)
        raise
    return kept(folder, claim, done, now)


def kept(folder: Path, claim: Claim, done: Telling, now: Moment) -> Telling:
    """What the tell `done` did with the claim `claim` of the scan's folder `folder`: marked
    waiting from `now` after a review, kept after a `pending` entry that went again or when
    nothing went from a claim that waits, else ended."""
    if done.went == "review":
        claims.write(folder, msgspec.structs.replace(claim, waits=now))
        return msgspec.structs.replace(done, ended=False, waits=True)
    waits = claim.waits is not None
    if done.again or (done.went == "nothing" and waits):
        return msgspec.structs.replace(done, ended=False, waits=waits)
    claims.ended(folder)
    return done
