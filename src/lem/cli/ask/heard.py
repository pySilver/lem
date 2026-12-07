"""The take of the owner's words from his Inbox that `lem ask show` and `lem ask took --inbox` run
first (`app/owner/heard.py`), from a command of the task's session."""

from typing import TYPE_CHECKING

from lem.app.owner import heard_inbox
from lem.app.sessions import here
from lem.app.tasks import alone_reach

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.owner.heard import Taken
    from lem.ports.plannotator import Plannotator


def words_of(folder: Path, slug: str, inbox: Plannotator) -> Taken:
    """The take of the owner's words in the task `slug`'s threads, from a command of the task's
    session in `folder`."""
    reach = alone_reach.Reach(here=here.bound(folder), inbox=inbox)
    return heard_inbox.from_inbox(reach, slug)
