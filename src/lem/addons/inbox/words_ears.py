"""What the server's take of the owner's words reads and reaches in one workspace (`words.py`):
the Inbox through the look's call of it (`words_reading.py`), and the reach of a word on a task in
no session, so the word wakes the task's live session."""

import os
from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.addons.inbox import words_reading
from lem.app.tasks import alone_reach

if TYPE_CHECKING:
    from lem.addons.inbox.client import Inbox
    from lem.ports.plannotator_messages import Threads
    from lem.store.places import Workspace


@dataclass(frozen=True, kw_only=True, slots=True)
class Ears:
    """What the take reads and reaches in one workspace: the Inbox, and the reach of a word on
    a task."""

    reading: Threads
    reach: alone_reach.Reach


def served(service: Inbox, where: Workspace) -> Ears:
    """What the take reads and reaches in the workspace `where`, through the look's call of
    the Inbox `service`."""
    return Ears(
        reading=words_reading.Reading(service),
        reach=alone_reach.served(where.checkout, os.environ),
    )
