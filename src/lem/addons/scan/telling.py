"""`lem scan tell`: after the reviewers, the verdicts of the scan's proposals into the report, one
Inbox message for each run whose proposals all have a verdict, and the end of the claim.

Each ended run that filed a proposal and whose message has no receipt gets the reviewer's
verdicts read again into its record and its report. Then its told file goes, written first when
every proposal has a verdict (`told.py`); a told file with no receipt goes again as it is, under
the same key. A run with a proposal that waits sends nothing yet and says which, and the next
scan's `tell` sends it; a proposal whose checkout does not read waits for no reviewer, and its
run goes with why. A run with no proposal sends nothing. The Inbox is bound only for a send,
and a send it refused is named at the end, after the claim ended, so a scan that cannot tell
blocks no other.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.addons.scan import claims, history, past, saving, told, verdicts
from lem.addons.scan.sending import HeldRun, SentRun, outcome_of
from lem.kernel.errors import Refusal
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.ports.plannotator import Inbox
    from lem.records.base import Moment
    from lem.records.scan_runs import Run


class Telling(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """What `tell` did: each run sent, each held, each send the Inbox refused."""

    sent: tuple[SentRun, ...]
    held: tuple[HeldRun, ...]
    failed: tuple[str, ...]


def untold(folder: Path) -> tuple[Run, ...]:
    """The ended runs that filed a proposal and whose message has no receipt."""
    runs = (run for _, run in past.ended_runs(history.kept(folder)))
    return tuple(
        run for run in runs if told.filed_of(run) and not received(folder, run)
    )


def received(folder: Path, run: Run) -> bool:
    """Whether the run's message has its receipt."""
    return told.path_of(folder, run).with_suffix(".json").is_file()


def judged(folder: Path, run: Run) -> Run:
    """The run with the verdicts read now, written into its record and its report."""
    done = msgspec.structs.replace(run, verdicts=verdicts.verdicts_of(run))
    saving.saved(folder, done)
    return done


def told_all(folder: Path, bind: Callable[[], Inbox], now: Moment) -> Telling:
    """Read the verdicts of each untold run, and send each that may go."""
    runs = (judged(folder, run) for run in untold(folder))
    outcomes = [outcome_of(folder, bind, run, now) for run in runs]
    return Telling(
        sent=tuple(one for one in outcomes if isinstance(one, SentRun)),
        held=tuple(one for one in outcomes if isinstance(one, HeldRun)),
        failed=tuple(one for one in outcomes if isinstance(one, str)),
    )


def unsent(telling: Telling) -> Refusal:
    """The refusal of a `tell` with a send the Inbox did not take, with what did go."""
    went = ", ".join(one.url for one in telling.sent) or "none"
    missed = "; ".join(telling.failed)
    return Refusal(
        "told-unsent",
        f"the owner's Inbox did not take {missed}; sent: {went}",
        "each told file that did not go stays with no receipt, and the next lem scan tell "
        "sends it again as it is, under the same key; run lem doctor for the Inbox",
    )


def told_runs(
    home: Path, caller: str | None, bind: Callable[[], Inbox], now: Moment
) -> Telling:
    """Tell the runs of the scan that may go, then end the claim of the session `caller`."""
    folder = claims.folder_of(home)
    claims.held_by(folder, caller)
    telling = told_all(folder, bind, now)
    claims.ended(folder)
    if telling.failed:
        raise unsent(telling)
    return telling
