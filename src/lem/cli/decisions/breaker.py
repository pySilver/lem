"""`lem decisions breaker`: the circuit breaker: record the stop and hold the task.

    lem decisions breaker SLUG --cause irreversible|criteria [--irreversible WHAT] --explainer NAME

It records the stop with its number, its cause, its document and the explainer page NAME of its
stop (the name `lem task explainer` printed), and holds the task with the line `breaker N waits
for the owner`. FILE is `breaker.md` of the task's folder unless named, in the form of
`templates/breaker.md`, which it keeps as `breaker-N.md`: refused without one of its parts,
without `handoff.md` beside it, with work in the worktree that no commit holds, while another
breaker of the task waits, for a task with its landing or ended, and without a page of the kind
`breaker` in the task's folder (`explainer-missing`). With no page and the skill that makes it
not installed, it blocks the task instead, prints `blocked: true` with the block, and keeps
`breaker.md` and `handoff.md` where they are. Its `say` is the one line the session shows: the
breaker in plain words, the board's address of the task's thread in the owner's Inbox, where the
board's server sends it, and that he may type his answer in the session; or the block and its
fix.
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
from lem.model.task import stop_pages
from lem.records.holds import Blocked
from lem.store import places

type Cause = Literal["irreversible", "criteria"]
type Irreversible = Literal["data", "system", "person", "money"]


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem decisions breaker`."""

    slug: str
    cause: Cause
    irreversible: Irreversible | None = None
    document: str | None = None
    explainer: str | None = None


class Held(msgspec.Struct, frozen=True, kw_only=True):
    """A breaker whose page cannot be made: the task, and the block in its place."""

    slug: str
    blocked: bool
    hold: Blocked


def run(call: Call) -> Envelope:
    """Trip the breaker, hold the task, and say its line with the thread's address; or block
    the task, and say the block."""
    folder = place.folder()
    space = places.workspace(folder)
    asked = Asked(
        cause=call.cause,
        kind=call.irreversible,
        document=call.document,
        explainer=call.explainer,
    )
    made = breaking.tripped(bound(space), folder, call.slug, asked)
    if isinstance(made, Blocked):
        held = Held(slug=call.slug, blocked=True, hold=made)
        return Envelope(
            ok=True,
            outcome=msgspec.Raw(msgspec.json.encode(held)),
            say=stop_pages.said(call.slug, made),
        )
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
        click.Option(
            ["--explainer"],
            help=(
                "the explainer page of the stop, the name lem task explainer printed "
                "(breaker-N.html); refused without it, unless the skill that makes it is "
                "missing, which blocks the task"
            ),
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="The circuit breaker: record the stop and hold the task.",
)
