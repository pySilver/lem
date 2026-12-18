"""The place of a review: the folder of its `review/sent.json` and that file's lock, and its Inbox
thread. Both reviews keep the same rules in separate places. A repository's messages are keyed by
its checkout and the scan's by Lem's home folder, so their keys never meet. Each entry keeps its
thread for a retry.

Questions compare by checkout and proposal name (`pairs_of`), and a repository's own questions
need no checkout. Two repositories in a scan can have the same proposal name, so `words_of` gives
the scan its label `NAME in REPOSITORY` and each place its command.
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
    """The place of the scan's review, in Lem's home folder `home`: its `review/sent.json` and its
    lock there, beside the scan's own folder and never in it, its messages keyed by that folder.
    """
    return Place(folder=home, thread=HOME_THREAD, keyed=home)


def pairs_of(names: Iterable[str]) -> frozenset[review_sent.Pair]:
    """The findings of a repository's review, by their proposals' names `names`, as the pairs
    its questions compare by: no checkout, and the name."""
    return frozenset((None, name) for name in names)


def words_of(thread: str) -> Words:
    """The words of the review whose thread is named `thread`: the scan's for its thread, a
    repository's for any other."""
    return HOME if thread == HOME_THREAD else REPOSITORY
