"""The short page of the board's address of a task's thread in the owner's Inbox
(`board/thread.py`), while it cannot go to the thread: the message is on its way, nothing of the
task waits for the owner now, or the Inbox has no address this page can open; or, for a read a
joined board relays, the thread's address as its button."""

from lem.board.inputs.parts import Input
from lem.board.inputs.text import Href, Plain


class Thread(Input, frozen=True, kw_only=True):
    """Why the address does not go to the thread now: a title, what it says, the address of
    the task on the board, and the thread's address when the page shows it as a button."""

    title: Plain
    said: Plain
    task: Href
    thread: Href | None = None
