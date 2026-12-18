"""`lem scan begin`: take the claim of the one scan of the Mac, and say what the run reads.

Under the lock `scan/scan.lock`: a claim of another session that stands and does not wait for
the owner's reply refuses the run with `running`, since when and in which session, and nothing is
written; a dead one, or one that waits, is taken over, and the claim says so. A claim of the
caller's own session is taken over too, while its agent runs: the owner stopped its run and typed
`/lem scan` again there.
Then each run of a dead scan that did not end makes its filings, before anything is read. Then the
run reads the checkouts of the machine's list, and the claim keeps what it printed, so that `lem
scan end` takes nothing else.
"""

from typing import TYPE_CHECKING

from lem.addons.scan import (
    claims,
    filing,
    history,
    past,
    reading,
    saving,
    standing,
)
from lem.kernel import locks
from lem.kernel.errors import Refusal
from lem.records.scan_claim import Claim, Taken

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    from lem.ports.terminal import Terminal
    from lem.records.base import Moment


def finish_dead(folder: Path, now: datetime) -> tuple[Moment, ...]:
    """Make the filings of each run that did not end, and end it; their moments."""
    runs = past.unended(history.kept(folder))
    for dead in runs:
        report = saving.report_of(folder, dead.at.date())
        saving.saved(folder, filing.finished(dead, report, now))
    return tuple(one.at for one in runs)


def taken_over(
    terminal: Terminal, before: Claim | None, caller: str, now: datetime
) -> Taken | None:
    """The claim this run takes over, dead, waiting for the owner's reply or of the session
    `caller`, None with no claim; refused while another session's stands and runs its scan."""
    if before is None:
        return None
    runs = before.waits is None and not claims.mine(before.session, caller)
    if runs and standing.stands(terminal, before, now):
        raise standing.running(before)
    return Taken(session=before.session, at=before.at, waits=before.waits)


def claim_of(home: Path, caller: str, taken: Taken | None, now: datetime) -> Claim:
    """The claim of this run: the dead runs' filings made first, then what the run reads."""
    folder = claims.folder_of(home)
    finished = finish_dead(folder, now)
    kept = history.kept(folder)
    reads = reading.reads_of(home, kept, now)
    return Claim(
        session=caller,
        at=now,
        took_over=taken,
        finished=finished,
        checkouts=reads.checkouts,
        gone=reads.gone,
        held=past.held_of(kept),
        filed=reads.filed,
        refuted=reads.refuted,
    )


def claimed(home: Path, terminal: Terminal, caller: str, now: datetime) -> Claim:
    """Take the claim for the session `caller` under the lock, and read what the run reads."""
    folder = claims.folder_of(home)
    with locks.held(folder / claims.LOCK):
        taken = taken_over(terminal, claims.read(folder), caller, now)
        claim = claim_of(home, caller, taken, now)
        claims.write(folder, claim)
    return claim


def begun(home: Path, terminal: Terminal, now: datetime) -> Claim:
    """The claim of this run of the scan, in the agterm session the command runs in."""
    caller = terminal.here()
    if not caller:
        raise Refusal(
            "no-session",
            "the scan runs in an agterm session, whose claim stops a second scan, and this "
            "command runs in none",
            "run /lem scan in an agterm session",
        )
    return claimed(home, terminal, caller, now)
