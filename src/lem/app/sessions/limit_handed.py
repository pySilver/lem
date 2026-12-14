"""The record of a hand-over under `update` that the wait for the plan limit refused
(`store/limit_handovers.py`), so that the board's server wakes its session when the wait ends
(the plan hooks-hold-after-the-keg-of-the-old-release-is-gone, decision 12).

The hand-over (`handing.py`) opens the fresh session inside `noted`: a refusal with the code
`plan-limit` (`limit_hold.CODE`) of an open of the why `update` goes on record with the task, the
session that asked and the moment, and is raised as it came, so that the session says it in one
line and stops. Any other refusal, and any other why, passes untouched.
"""

import contextlib
from typing import TYPE_CHECKING

from lem.app.sessions import limit_hold
from lem.kernel.errors import Refusal
from lem.store import limit_handovers

if TYPE_CHECKING:
    from collections.abc import Generator
    from datetime import datetime

    from lem.app.sessions.here import Here

# The why of the hand-over of a session whose plugin folder an update removed.
UPDATE = "update"


@contextlib.contextmanager
def noted(
    here: Here, slug: str, session: str, why: str, now: datetime
) -> Generator[None]:
    """Run the open inside; a refusal of the wait for the plan limit of an open for `why`
    `update` goes on record for the task `slug` and its session `session` first."""
    try:
        yield
    except Refusal as refusal:
        if why == UPDATE and refusal.code == limit_hold.CODE:
            held = limit_handovers.Held(
                checkout=str(here.where.checkout), task=slug, session=session, at=now
            )
            limit_handovers.noted(limit_hold.home_of(here), held)
        raise
