"""`lem session next`: the change of phase: open the next session.

    lem session next SLUG [--same]

It opens the session of the phase the task's record now gives, after a check of `handoff.md`,
and gives the line that closes the old one once the owner has left it
(`app/sessions/handing.py`). The owner's own session of a here shape never closes, so its line
names the fresh session and says this one stays his. `--same` is the owner's hand off inside a
phase. It waits for the task's running work first. An update of Lem hands no task over by
itself: a live session goes on with its texts, and the session of the next phase takes the new
ones. But a session whose plugin folder an update removed (`plugin_gone.gone_of`) has no hooks,
and its hand-over opens with the why `update`, an open that Lem starts by itself after a
release, which waits while a session waits for the plan limit; else the why is `handoff`.
"""

import os
from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.sessions import handing, here, log
from lem.cli import place, plugin_gone
from lem.kernel import clock

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem session next`."""

    slug: str
    same: bool = False


def run(call: Call) -> Envelope:
    """Open the next session of the task."""
    bound = here.bound(place.folder())
    made = handed(bound, call)
    acts = log.read(bound.folder(made.task))
    own = log.opened_here(acts, made.old)
    return here.enveloped(made, said(made, own=own), made.close)


def said(made: handing.Handed, *, own: bool) -> str:
    """The line for the owner: for his own session of a here shape (`own`), the fresh
    session's name and that this one stays his; else that this one closes once he left it."""
    if own:
        return (
            f"{made.task} goes on in a fresh session for the phase {made.phase}, "
            f"`{made.name}`; this session stays open for the owner to use, and the task "
            "needs nothing more of it"
        )
    return (
        f"{made.task} goes on in a fresh session for the phase {made.phase}; this one "
        "closes once the owner has left it"
    )


def handed(bound: here.Here, call: Call) -> handing.Handed:
    """The hand-over of the task, with the why `why_of` gives."""
    now = clock.now()
    why = why_of()
    return handing.hand_on(bound, call.slug, same=call.same, now=now, why=why)


def why_of() -> str:
    """Why the fresh session opens: `update` when an update removed the caller's plugin
    folder, else `handoff`."""
    return handing.UPDATE if plugin_gone.gone_of(os.environ) else handing.HANDOFF


COMMAND = click.Command(
    "next",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--same"],
            is_flag=True,
            help="the owner's hand off: a fresh session for the same phase",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="The change of phase: open the next session.",
)
