"""The owner's picks on the scan's review in Lem's home folder: each Keep or Drop he sent on a
question of the home review is written in the repository its question names, by the read of every
review's picks (`addons/proposals/review_picks.py`) with the home folder as the review's place
(`docs/plans/2026-12-14-scan-review-in-lem-home.md`, task 4, criterion 2; decisions 2 and 3).

A question of the home review binds the pair of its finding's checkout and the proposal's name, so
a Keep on shop's "scan of 2026-12-14 #1" writes one item in shop's backlog and none in blog's. A
checkout reads when it is on the machine's list (`board/workspaces.listed`) and its state folder is
there (`review_writes.reads`): a Keep or a Drop on a question whose checkout does not read is saved
as waiting for it, and is written by the first read after that checkout is on the list again, from
`review/sent.json` alone, with no read of the Inbox (`review_waits.py`).

`taken` reads through the Inbox bound to Lem's home folder; `waited` writes only the answers that
wait, with no Inbox; `picks_of` is the call of `lem scan review` and `lem scan tell`, and the
board's home look (`addons/inbox/home_picks.py`) takes the first two as its Inbox runs or not.
None of them reads or writes anything when the home folder holds no `review/sent.json`.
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
