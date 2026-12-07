"""Which message of a task's thread is a reply of the owner's that may answer an ask
(`replies.py`): every message of his, whatever its text, but one that Lem 0.4.26 took as his word
("go alone", "with me", "busy", "back") and kept on the task's record (`Task.heard`), so that
such a reply never comes back as a note on an ask that still waits
(`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, task 4 and question 9 of its
plan talk). 0.4.28 or later may drop the test of `Task.heard` with the key."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Collection

    from lem.ports.plannotator_threads import ThreadMessage

PERSON = "person"


def answering(message: ThreadMessage, heard: Collection[str]) -> bool:
    """Whether `message` is the owner's and no reply that Lem 0.4.26 took as his word, whose
    ids are `heard`: a reply that may answer an ask."""
    return message.author.kind == PERSON and message.id not in heard
