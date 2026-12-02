"""A task's session on record, written as the `session-start` hook writes it: the hook's own
frame (`hooks.session.frame`) of the line's JSON, appended in one write by the hook's own append
(`hooks.raw.append`). Only the hook writes `sessions.jsonl` in Lem; a case that needs a session
on record without a hook's run writes it here, so its bytes are the hook's."""

from typing import TYPE_CHECKING

import msgspec

from lem.hooks import raw
from lem.hooks import session as hook
from lem.store import guard
from lem.store.sessions import SESSIONS

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.sessions import SessionLine


def append(folder: Path, line: SessionLine) -> None:
    """Put `line` on record in the task folder `folder`, whose state folder is made a state
    folder of this form first, as the store makes it."""
    guard.writable(folder.parents[1])
    path = folder / SESSIONS
    if not raw.append(str(path), hook.frame(msgspec.json.encode(line))):
        message = f"{path} did not take the session's line"
        raise OSError(message)
