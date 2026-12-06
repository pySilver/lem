"""`lem ask close`: withdraw an ask whose wait left another way.

    lem ask close SLUG ID --why WHY

For an ask whose wait ended with no answer of the owner: the task was dropped, or a breaker
replaced the question. Each question of it that still waits is withdrawn: in the Inbox, for an
ask the Inbox took, with `No longer asked: WHY` as the message the owner reads there; and each
page of it that runs stops. A session at its start closes no ask before it read his replies with
`lem ask show`.
"""

import os

import click
import msgspec

from lem.app.asks import close, inbox
from lem.cli import place


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem ask close`."""

    slug: str
    ask: str
    why: str


def run(call: Call) -> close.Closed:
    """Withdraw the ask."""
    folder = place.folder()
    bound = inbox.bound(folder, os.environ)
    return close.close(folder, call.slug, (call.ask, call.why), bound)


COMMAND = click.Command(
    "close",
    params=[
        click.Argument(["slug"]),
        click.Argument(["ask"]),
        click.Option(
            ["--why"],
            required=True,
            help="why the ask no longer waits, which the owner reads",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="Withdraw an ask whose wait left another way, with no answer of the owner.",
)
