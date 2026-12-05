"""`lem decisions breaker`: the circuit breaker: record the stop and hold the task.

    lem decisions breaker SLUG --cause irreversible|criteria [--irreversible WHAT]

It records the stop with its number, its cause and its document, and holds the task with the
line `breaker N waits for the owner`. FILE is `breaker.md` of the task's folder unless named, in
the form of `templates/breaker.md`, which it keeps as `breaker-N.md`: refused without one of its
parts, without `handoff.md` beside it, with work in the worktree that no commit holds, while
another breaker of the task waits, and for a task with its landing or ended. Its `say` is the
one line the session shows: the breaker in plain words, the board's address of the task's
thread in the owner's Inbox, where the board's server sends it, and that he may type his answer
in the session.
"""

from typing import Literal

import click
import msgspec

from lem.app.decisions import breaker as breaking
from lem.app.decisions.stopping import Asked
from lem.app.landing.frame import bound
from lem.cli import place, thread
from lem.cli.words import choice
from lem.kernel.envelope import Envelope
from lem.model.owner import inbox_line
from lem.store import places

type Cause = Literal["irreversible", "criteria"]
type Irreversible = Literal["data", "system", "person", "money"]


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem decisions breaker`."""

    slug: str
    cause: Cause
    irreversible: Irreversible | None = None
    document: str | None = None


def run(call: Call) -> Envelope:
    """Trip the breaker, hold the task, and say its line with the thread's address."""
    folder = place.folder()
    space = places.workspace(folder)
    asked = Asked(cause=call.cause, kind=call.irreversible, document=call.document)
    made = breaking.tripped(bound(space), folder, call.slug, asked)
    link = thread.link(space, call.slug)
    return Envelope(
        ok=True,
        outcome=msgspec.Raw(msgspec.json.encode(made)),
        say=inbox_line.breaker(made.id, made.what, call.slug, link),
    )


COMMAND = click.Command(
    "breaker",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--cause"], required=True, type=choice(Cause), help="why the breaker trips"
        ),
        click.Option(
            ["--irreversible"],
            type=choice(Irreversible),
            help="with --cause irreversible: what no later no can undo",
        ),
        click.Option(
            ["--document"],
            help="the breaker's document (default: breaker.md of the task)",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="The circuit breaker: record the stop and hold the task.",
)
