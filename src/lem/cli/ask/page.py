"""`lem ask page`: show an ask's questions that still wait on one page over the task's session at
the Mac, and wait for the owner's answer there.

    lem ask page SLUG ID [--again]

The session runs it in the background, from the task's agterm session. A talk's page, which waits in
the task's Inbox thread, is that thread alone in the session's overlay, at the Inbox's address (its
tailnet address for a session another Mac presents): it ends when no question of the ask waits on
record (`answered` or `withdrawn`) or when the owner closes it (`dismissed`), and a page that cannot
show is refused with one line, its why and the thread's link (`thread-not-shown`). The command reads
that ask before it looks for the agterm session, so outside agterm it is refused with the thread's
link (`thread_page.outside`). Every other page (the criteria's for his yes, and a talk's page of Lem
0.4.27) is `plannotator annotate` with its sharing off, in the session's overlay with no focus
taken, and the session is marked as waiting for the owner while the page runs. A session another Mac
presents gets the page on that Mac, over the tailnet (`--tailscale`). The command ends with the
page: his answer read as `lem ask took --page N` reads it (`answered`), his close with no answer
(`dismissed`), or Lem's close, reported by its cause: his answer typed in the terminal (`answered`),
or a withdrawal (`withdrawn`), whose `say` is the move's line with the thread's link when a move
took its questions to his Inbox while he was away from the Mac. After his close no page of the ask
opens again until the owner asks for it: `--again`, which the session passes only on his word. A
line opens no page, and neither does an ask of the Inbox that is no talk's page, nor an ask whose
questions a move took (`ask-in-inbox`).
"""

import os

import click
import msgspec

from lem.app.asks import at_mac, page, thread_page
from lem.cli import place


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem ask page`."""

    slug: str
    ask: str
    again: bool = False


def run(call: Call) -> page.Paged:
    """Show the ask at the Mac, and read the page's end."""
    folder = place.folder()
    away = thread_page.outside(folder, call.slug, call.ask)
    mac = at_mac.bound(folder, os.environ, away)
    return page.page(folder, call.slug, (call.ask, call.again), mac)


COMMAND = click.Command(
    "page",
    params=[
        click.Argument(["slug"]),
        click.Argument(["ask"]),
        click.Option(
            ["--again"],
            is_flag=True,
            help="open the page again after the owner closed one: only on the owner's word",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help=(
        "Show an ask's questions on one page over the task's session at the Mac, a talk's "
        "page as its Inbox thread, and wait."
    ),
)
