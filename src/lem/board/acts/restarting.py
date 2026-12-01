"""A fresh session beside the one the guard stopped, on the owner's "Open a session" while the stop
stands: `lem session open SLUG --why stopped`, after the guard's one more look, which may open
nothing and say why (`serve.act_session` and `NOT_OPENED` on `main`). A stopped session that is
gone, or a task the guard no longer watches (one outside building, ready and landing with no hold,
such as an open, landed or dropped one), takes the open of a task with none, so that the button of
its "no session" row opens one.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.app.sessions import guard_steps, here
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from lem.board.acts.asked import Asked

# What the board says when the open beside a stopped session opened nothing, by the guard's
# reason (`serve.NOT_OPENED` on `main`).
NOT_OPENED = MappingProxyType(
    {
        "working": "Its session works again, so no session was opened.",
        "unread": (
            "The board cannot read whether its session works, and its stop no longer "
            "waits for you, so no session was opened beside it."
        ),
    }
)
# The guard's reasons that leave the open to the one of a task with none: the stopped session is
# gone, or the task is outside the statuses the guard watches.
UNWATCHED = frozenset(("gone", "status"))
GOES_ON = "Its agent reads the task’s state and goes on from there."


def beside(asked: Asked) -> str | None:
    """A fresh session beside the one the guard stopped, while the stop stands; None when that
    session is gone or the guard no longer watches the task, which takes the open of a task
    with none."""
    bound = here.bound(asked.checkout)
    acted = guard_steps.stepped(bound, asked.slug, "restart", None, asked.now)
    if acted.why in UNWATCHED:
        return None
    if not acted.acted:
        why = NOT_OPENED.get(acted.why or "", acted.say)
        raise Refusal("not-opened", why, "read the task's page again")
    if acted.problem is not None:
        return f"A session of the task opened in agterm. {GOES_ON} {acted.problem}"
    slug = asked.slug
    return (
        f"A session of the task opened in agterm beside the one that stopped, which "
        f"agterm now names “{slug} · replaced”. {GOES_ON}"
    )
