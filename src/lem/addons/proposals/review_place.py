"""The place of a review: the folder that holds its `review/sent.json` and that file's lock, the
name of its thread in the owner's Inbox, and the folder whose hash keys its messages
(`docs/plans/2026-12-14-scan-review-in-lem-home.md`, task 1, decision 1).

A repository's review lives in the repository's state folder, in the thread `proposals-review`,
its messages keyed by its checkout (`of_repository`). The scan's review lives in Lem's home folder,
in the thread `proposals-scan-review`, its messages keyed by that folder (`of_home`), so a key of
the one never meets a key of the other. The modules of the review (`review_sent.py`,
`review_due.py`, `review_page.py`, `review_picks.py`) hold one set of rules for both, and the
caller gives the place: no copy of their rules for the scan.

The place opens each new entry of `sent.json` (`review_sent.opened`), which keeps the thread's
name, so a `pending` entry goes again in its own thread from the entry alone. A question of the
scan's review names its finding's checkout as well (`review_sent.Asking.checkout`), since two
repositories may each hold a finding of one name: every comparison of a review's questions is by
the pair of that checkout, None in a repository's review, and the proposal's name (`pairs_of`).

Each place has its own words for the owner and for the agent (`words_of`, by the entry's thread):
the command that runs it, `lem proposals` or `lem scan`, what the page names each finding by, its
name or its label `NAME in REPOSITORY` (decision 4), and what its review asks.
"""

from pathlib import Path
from typing import TYPE_CHECKING, Final

import msgspec

from lem.addons.proposals import review_sent

if TYPE_CHECKING:
    from collections.abc import Iterable


# The scan's review thread, in the Inbox project of Lem's home folder.
HOME_THREAD: Final = "proposals-scan-review"


class Words(msgspec.Struct, frozen=True, kw_only=True):
    """A place's words: the command that runs its review; what its page names each finding
    by; whose findings its review asks; and what a kept one becomes."""

    command: str
    by: str
    passed: str
    kept: str


# The words of a repository's review, and those of the scan's review in Lem's home folder.
REPOSITORY: Final = Words(
    command="lem proposals",
    by="name",
    passed="of the night and the retro",
    kept="a backlog item",
)
HOME: Final = Words(
    command="lem scan",
    by="label",
    passed="of the scan, each in the repository that owns its cause",
    kept="a backlog item of its repository",
)


class Place(msgspec.Struct, frozen=True, kw_only=True):
    """Where a review lives: the folder of its `review/sent.json` and of that file's lock, the
    name of its thread in the Inbox, and the folder whose hash keys its messages."""

    folder: Path
    thread: str
    keyed: Path


def of_repository(state: Path, checkout: Path) -> Place:
    """The place of the review of the repository `checkout`, whose state folder is `state`."""
    return Place(folder=state, thread=review_sent.THREAD, keyed=checkout)


def of_home(home: Path) -> Place:
    """The place of the scan's review, in Lem's home folder `home`: its `review/sent.json` and
    its lock there, beside the scan's own folder and never in it (decision 9), its messages
    keyed by that folder."""
    return Place(folder=home, thread=HOME_THREAD, keyed=home)


def pairs_of(names: Iterable[str]) -> frozenset[review_sent.Pair]:
    """The findings of a repository's review, by their proposals' names `names`, as the pairs
    its questions compare by: no checkout, and the name."""
    return frozenset((None, name) for name in names)


def words_of(thread: str) -> Words:
    """The words of the review whose thread is named `thread`: the scan's for its thread, a
    repository's for any other."""
    return HOME if thread == HOME_THREAD else REPOSITORY
