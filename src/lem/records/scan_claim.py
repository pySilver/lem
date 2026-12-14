"""The claim of the one scan of the Mac, `scan/claim.json` in Lem's home folder: the agterm
session that runs it, the run's moment, and what `lem scan begin` printed for it.

`lem scan begin` writes it under the lock `scan/scan.lock`, and `lem scan tell` removes it, but
not after a tell that sends the agent back to `lem scan review`, to its page or to the tell. A
claim stands while its session is live (`app/sessions/agents.py`, `live`); one whose session left
agterm's tree, or whose main pane holds only a shell, is taken over by the next `begin`, which
names it in `took_over`, and so is one that a `begin` in its own session finds.
"""

from lem.records.base import Frozen, Moment
from lem.records.scan_reads import Cause, Checkout, Held, Unread


class Taken(Frozen, frozen=True, kw_only=True):
    """A claim of a scan whose session had ended, or whose own session began again: its
    session and its run's moment."""

    session: str
    at: Moment


class Claim(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The session of the scan that runs and its moment, the dead claim it took over, the runs
    of dead scans whose filings it finished first, and what it printed: each checkout it reads,
    each it could not, the held findings, and the filed and refuted causes."""

    session: str
    at: Moment
    took_over: Taken | None
    finished: tuple[Moment, ...]
    checkouts: tuple[Checkout, ...]
    gone: tuple[Unread, ...]
    held: tuple[Held, ...]
    filed: tuple[Cause, ...]
    refuted: tuple[Cause, ...]
