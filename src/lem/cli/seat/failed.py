"""`lem seat failed`: record a seat's error and take the permitted fallback or block.

    lem seat failed SLUG ROLE --seat SEAT --error KIND [--said LINE] [--only-fallback SEAT|none]

This command takes the reviewer, the planner, the merge agent and the three workers (the builder,
whose seat the investigator and the scout take too, the tester and the writer); the brainstorm's
fallback is in `lem seat show SLUG brainstorm`, and an expert's in the grilling. A worker's
stand-in goes into the task's own list of them, beside the other seats'
(`Task.worker_stand_ins`). A stage with a limit names the one fallback it checked, or
`none`. The configured fallback stands in if allowed, or the task is blocked with the
seat named (`app/sessions/seats.py`). A block's one place is the board's server's message in the
owner's Inbox: then the command's `say` is the one line the session shows, with the board's
address of the task's thread and that he may type his answer in the session.
"""

from typing import Literal

import click
import msgspec

from lem.app.sessions import here, seats
from lem.cli import place
from lem.cli.seat import blocked
from lem.cli.words import choice
from lem.kernel import clock
from lem.kernel.envelope import Envelope
from lem.kernel.errors import Refusal
from lem.records.work import SeatError, StandIn
from lem.store import places

type Role = Literal["reviewer", "planner", "merger", "builder", "tester", "writer"]


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem seat failed`."""

    slug: str
    role: Role
    seat: str
    error: SeatError
    said: str | None = None
    only_fallback: str | None = None


def run(call: Call) -> Envelope:
    """The fallback stands in, or the task is blocked and the line of the block is said."""
    said = call.said
    if said is not None and (not said.strip() or "\n" in said):
        raise Refusal(
            "said",
            "--said is the agent's own line of the error, one line of text",
            "give its line again, or leave --said out",
        )
    failure = StandIn(
        seat=call.role,
        failed=call.seat,
        error=call.error,
        said=said.strip() if said else None,
        at=clock.now(),
    )
    folder = place.folder()
    decided = seats.failed(
        here.local(folder), call.slug, failure, only_fallback=call.only_fallback
    )
    return Envelope(
        ok=True,
        outcome=msgspec.Raw(msgspec.json.encode(decided)),
        say=blocked.line_of(places.workspace(folder), decided),
    )


COMMAND = click.Command(
    "failed",
    params=[
        click.Argument(["slug"]),
        click.Argument(["role"], type=choice(Role)),
        click.Option(
            ["--seat"],
            required=True,
            help="the seat the stage opened, as `lem seat show` printed it",
        ),
        click.Option(
            ["--error"],
            required=True,
            type=choice(SeatError),
            help="missing, login, tokens, usage-limit or model",
        ),
        click.Option(["--said"], help="the agent's own line of the error"),
        click.Option(
            ["--only-fallback"],
            metavar="SEAT|none",
            help="allow only this configured fallback, or none, under the task's limits",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="Record a seat's error and take the permitted fallback or block the task.",
)
