"""Whether the claim of a scan still stands: its session is live by `agents.live` (agterm lists it
and an agent runs in its main pane, or it opened under a minute ago), from the trees of every open
window of this Mac, read once (the plan of 2026-12-08, question 3). The scan of a scheduled job
and the one the owner starts may run in two windows, and one window's tree lists only its own.

A claim whose session left every tree, or whose pane holds only a shell, is dead, and the next
`lem scan begin` takes it over. A tree agterm cannot give takes over nothing: the scan that
holds the claim may run, and `begin` is refused with agterm's words.
"""

from typing import TYPE_CHECKING

from lem.app.sessions import agents, seen
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.ports.terminal import Unreadable

if TYPE_CHECKING:
    from datetime import datetime

    from lem.ports.terminal import Terminal
    from lem.records.scan_claim import Claim


def stands(terminal: Terminal, claim: Claim, now: datetime) -> bool:
    """Whether the session of `claim` still runs its scan, in any window; refused when agterm
    gives no tree of one of them."""
    found = terminal.everywhere()
    if isinstance(found, Unreadable):
        raise seen.Unlisted(found.why)
    grounds = {key.upper(): words for key, words in found.items()}
    session = claim.session.upper()
    return agents.live(
        grounds.get(session), listed=session in grounds, opened=claim.at, now=now
    )


def running(claim: Claim) -> Refusal:
    """The refusal of a second scan while `claim` stands: since when, and in which session."""
    since = clock.minute(claim.at)
    return Refusal(
        "running",
        f"a scan runs since {since} in the agterm session {claim.session}; this one writes "
        "nothing",
        "nothing to do: the next scan starts after it, and the owner closes that session to "
        "end it at once",
    )
