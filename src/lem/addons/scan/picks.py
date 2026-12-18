"""The owner's picks on the scan's home review: each Keep or Drop is written in the checkout its
question names (`addons/proposals/review_picks.py`), since a name alone could put the item in
another repository.

A pick for a checkout off the list or with no state folder is saved. Once that checkout reads
again, `review_waits.py` takes the answer from `review/sent.json` alone, so the board can call
`waited` even with the Inbox down. With a live Inbox, `taken` reads the home thread too. Without
the home record, neither has work.
"""

from typing import TYPE_CHECKING

from lem.addons.proposals import review_picks, review_sent, review_waits
from lem.board import workspaces
from lem.store import reviewer_items

if TYPE_CHECKING:
    import datetime as dt
    from pathlib import Path

    from lem.addons.proposals.noting import Threads
    from lem.ports.plannotator import Inbox


def taken(threads: Threads, home: Path, today: dt.date) -> review_picks.Taken:
    """Save each pick the owner sent on a question of the home review of Lem's home folder
    `home`, read through `threads`, in the checkout its question names, and write each answer
    that waits for a checkout that reads now; on `today`: what it saved and closed."""
    if not review_sent.path_of(home).is_file():
        return review_picks.Taken()
    here = frozenset(workspaces.listed(home))
    return review_picks.taken(threads, home, today, here)


def waited(home: Path, today: dt.date) -> review_picks.Taken:
    """Write each answer of the home review of `home` that waits for a checkout that reads
    now, on `today`, with no read of the Inbox: what it saved."""
    if not review_sent.path_of(home).is_file():
        return review_picks.Taken()
    here = frozenset(workspaces.listed(home))
    if not review_waits.ready(review_sent.read(home), here):
        return review_picks.Taken()
    with reviewer_items.held(home):
        return review_picks.saved(home, (), (), today, here)


def picks_of(home: Path, inbox: Inbox | None, today: dt.date) -> review_picks.Taken:
    """The owner's picks of the home review of `home` that a read through `inbox` saved on
    `today`; with no Inbox, or with one that does not run while the read would call it, only
    the answers that wait, written with no read of the Inbox."""
    if inbox is None:
        return waited(home, today)
    if review_picks.reads(home) and not inbox.status().running:
        return waited(home, today)
    return taken(inbox, home, today)
