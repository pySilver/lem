"""`lem proposals tell`: the one message the repository's review owes the owner's Inbox now.

    lem proposals tell [--explainer PATH]

It sends one entry of the review thread a call (`addons/proposals/telling.py`): an entry that
waits as `pending`, as it is; with no `--explainer`, the retro's count alone or the withdrawal of
the review's open questions; with `--explainer PATH`, the review that `lem proposals review` chose,
its page attached. It refuses a due review with no page, and a page that does not name each chosen
finding by its name. The retro's session runs it at its step 7, after `lem proposals review`.
"""

import os

import click
import msgspec

from lem.addons.proposals import telling
from lem.app.asks import inbox
from lem.cli import place
from lem.kernel import clock
from lem.store import places


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem proposals tell`."""

    explainer: str | None = None


def run(call: Call) -> telling.Telling:
    """Send the owner's Inbox the one message the review owes it now."""
    folder = place.folder()
    space = places.workspace(folder)
    bound = inbox.bound(folder, os.environ)
    return telling.told(bound, space.checkout, space.state, clock.now(), call.explainer)


COMMAND = click.Command(
    "tell",
    params=[
        click.Option(
            ["--explainer"],
            type=click.Path(dir_okay=False, resolve_path=True, path_type=str),
            default=None,
            help=(
                "the explainer page of the review that lem proposals review chose, which "
                "names each chosen finding by its name"
            ),
        )
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help=(
        "Send the owner's Inbox the one message the repository's review owes it now: a "
        "message that waits to go again, the retro's count, the withdrawal of the review's "
        "open questions, or, with --explainer, the new review with its page."
    ),
)
