"""`lem ask page`: show an ask's questions that still wait on one page over the task's session at
the Mac, and wait for the owner's answer there.

    lem ask page SLUG ID [--again]

The session runs it in the background, from the task's agterm session. The page is `plannotator
annotate` with its sharing off, in the session's overlay with no focus taken, and the session
is marked as waiting for the owner while the page runs. A session another Mac presents gets the
page on that Mac, over the tailnet (`--tailscale`). The command ends with the page: his answer
read as `lem ask took --page N` reads it (`answered`), his close with no answer (`dismissed`), or
Lem's close, reported by its cause: his answer typed in the terminal (`answered`), "go alone" or
"busy" (`stopped`), or a withdrawal (`withdrawn`). After his close no page of the ask opens again
until the owner asks for it: `--again`, which the session passes only on his word. A line opens
no page.
"""

import os

import click
import msgspec

from lem.app.asks import at_mac, page
from lem.cli import place


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem ask page`."""

    slug: str
    ask: str
    again: bool = False


def run(call: Call) -> page.Paged:
    """Show the ask at the Mac, and read the page's end."""
    folder = place.folder()
    mac = at_mac.bound(folder, os.environ)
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
    help="Show an ask's questions on one page over the task's session at the Mac, and wait.",
)
