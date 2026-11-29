"""`lem serve restart`: stop the board server and start it again.

    lem serve restart

The server of this install and home folder ends, and a new one starts on the same port, both
under the serve lock, so that no `lem serve ensure` of another session starts a server between
them; it prints the new server's pid and the board's address. With no server that runs, it
starts one, as `lem serve ensure` does. A server of another install stays as `ensure` keeps it,
and `LEM_SERVE=off` starts nothing and ends nothing.
"""

import os
from typing import TYPE_CHECKING

import click
import msgspec

from lem.board import restart
from lem.cli import place

if TYPE_CHECKING:
    from lem.board.facts import Shown


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem serve restart`."""


def run(call: Call) -> Shown:
    """Stop the server and start it again, and say which serves."""
    return restart.restart(os.environ, place.folder())


COMMAND = click.Command(
    "restart",
    params=[],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="Stop the board server and start it again, under the serve lock.",
)
