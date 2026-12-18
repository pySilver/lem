"""The claim of the one scan of the Mac, `scan/claim.json` in Lem's home folder: the agterm
session that runs it, the run's moment, what `lem scan begin` printed for it, and the moment its
review went, after which it waits for the owner's reply.

`lem scan begin` writes it under the lock `scan/scan.lock`. `lem scan tell` marks it waiting when
its message went as a review, so that the session's `lem scan review` reads his reply; it removes
it after a withdrawal, or when nothing went and the claim does not wait, but not after a tell that
sends the agent back to `lem scan review`, to its page or to the tell. A claim stands while its
session is live (`app/sessions/agents.py`, `live`); one whose session left agterm's tree, or whose
main pane holds only a shell, is taken over by the next `begin`, which names it in `took_over`,
and so is one that waits, and one that a `begin` in its own session finds.
"""

from lem.records.base import Frozen, Moment
from lem.records.scan_reads import Cause, Checkout, Held, Unread


class Taken(Frozen, frozen=True, kw_only=True):
    """A claim of a scan whose session had ended, whose own session began again, or that waited
    for the owner's reply: its session, its run's moment, and the moment its review went when
    it waited."""

    session: str
    at: Moment
    waits: Moment | None = None


class Claim(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The session of the scan and its moment, the claim it took over, the runs of dead scans
    whose filings it finished first, and what it printed: each checkout it reads, each it could
    not, the held findings, and the filed and refuted causes; and the moment its review went,
    null while the scan runs."""

    session: str
    at: Moment
    took_over: Taken | None
    finished: tuple[Moment, ...]
    checkouts: tuple[Checkout, ...]
    gone: tuple[Unread, ...]
    held: tuple[Held, ...]
    filed: tuple[Cause, ...]
    refuted: tuple[Cause, ...]
    waits: Moment | None = None
