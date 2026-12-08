"""The read of one task's record for a command on it: every command that acts on a named task
reads its record through `checked`.

No release stops a task (the owner's ruling of 2026-12-08, "The task runs on"): a task begun on
any older release runs on, and the store reads the stop of an older Lem gone
(`store/old_stop.py`). A task begun on a newer release is the store's refusal of the write
(`newer-release`), whose caller is the older Lem.
"""

from typing import TYPE_CHECKING

from lem.store import tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record


def checked(state: Path, slug: str) -> Record:
    """The record of `slug`, read for a command on it."""
    return tasks.read(state, slug)
