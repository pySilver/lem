"""`lem ask show`: what of a task's questions to the owner waits for the session.

    lem ask show SLUG

Every session of the task runs it at its start and on a wake. It sends each ask of the Inbox that
has no receipt as the session that runs it (a line or the criteria of a talk wait in the session,
and nothing sends them; a move of its open questions to the Inbox while the owner is away from the
Mac is an ask of the Inbox), then lists the task's asks, a moved ask whose questions wait with the
line the session says of the move, the owner's replies in their
threads that no `lem ask took` handled (each by its id), the waits no ask carries (an open card
question of the release before, and the interview or the criteria that wait for the owner with no
ask open for them), and each note of the release before that Lem's server keeps in the task's
thread, with the owner's replies to it, which it marks read. Any text of the owner's is a reply
like any other, "go alone" or "with me" too.
"""

import os

import click
import msgspec

from lem.app.asks import inbox, show
from lem.app.sessions import identity
from lem.cli import place


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem ask show`."""

    slug: str


def run(call: Call) -> show.Shown:
    """Send each ask with no receipt, then list what waits for the session."""
    folder = place.folder()
    bound = inbox.bound(folder, os.environ)
    return show.show(folder, call.slug, bound, identity.current(os.environ))


COMMAND = click.Command(
    "show",
    params=[click.Argument(["slug"])],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="What of a task's questions to the owner waits: replies, unsent asks, old waits.",
)
