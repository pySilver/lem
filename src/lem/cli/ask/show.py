"""`lem ask show`: what of a task's questions to the owner waits for the session.

    lem ask show SLUG

Every session of the task runs it at its start and on a wake. It sends each ask of the Inbox that
has no receipt as the session that runs it (an ask of a talk waits in the session, and nothing
sends it), then lists the task's asks, the owner's replies in their
threads that no `lem ask took` handled (each by its id), the waits no ask carries (an open card
question of the release before, and the interview or the criteria that wait for the owner with no
ask open for them), and each note of the release before that Lem's server keeps in the task's
thread, with the owner's replies to it, which it marks read. Before all that, it takes each reply
of the owner's in the task's threads whose whole text is one of his five words ("go alone", "go
alone, plan only", "with me", "busy", "back") as his word, which no other take ran before, and
lists each in `words`: such a reply is no answer.
"""

import os

import click
import msgspec

from lem.app.asks import inbox, show
from lem.cli import place
from lem.cli.ask.put import SESSION
from lem.cli.owner import machine


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem ask show`."""

    slug: str


def run(call: Call) -> show.Shown:
    """Take the owner's words, send each ask with no receipt, then list what waits for the
    session."""
    folder = place.folder()
    bound = inbox.bound(folder, os.environ)
    words = machine.words_of(folder, call.slug, bound)
    shown = show.show(folder, call.slug, bound, os.environ.get(SESSION))
    return msgspec.structs.replace(shown, words=words)


COMMAND = click.Command(
    "show",
    params=[click.Argument(["slug"])],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="What of a task's questions to the owner waits: replies, unsent asks, old waits.",
)
