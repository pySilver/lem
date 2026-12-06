"""The board's address of a task's thread in the owner's Inbox, for the command that puts the
task in a wait whose one place is the Inbox (`board/thread_address.py`): a breaker, a plan to
read, a merge that calls him, a block, one more fact."""

import os
from typing import TYPE_CHECKING

from lem.board import thread_address

if TYPE_CHECKING:
    from lem.store.places import Workspace


def link(space: Workspace, slug: str) -> str | None:
    """The address at this machine of the thread of task `slug`, or None."""
    return thread_address.address(os.environ, space.checkout, slug)
