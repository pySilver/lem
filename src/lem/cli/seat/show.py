"""`lem seat show`: the seat in use for a task's role.

    lem seat show SLUG ROLE

The fallback while it stands in for the task, else the seat the settings name, with where it
comes from (`app/sessions/seats.py`). The brainstorm's seat comes with its `fallback`, the seat
that opens the brainstorm when its own gives an error, or null when none may, and with
`command` and `fallback_command`: on Codex, the line its companion runs, Lem's one interactive
Codex line; null on Claude Code, and the second null with no fallback. A worker's seat at Lem's
default is the one its lead starts: on Codex `lem seat run`'s, on Claude Code the model and the
effort of the agent file its Agent tool reads (`app/sessions/worker_start.py`); it comes with
that file in `definition`, null when a settings file or a stand-in names the seat, and with
`origin`, where its model and its effort come from. The planner's seat comes with its
`command`: on Codex, the line the plan talk's pair runs for its defender, Lem's one interactive
Codex line; null on Claude Code.
"""

from typing import Literal

import click
import msgspec

from lem.app.sessions import here, pair_seat, seating, seats
from lem.cli import place
from lem.cli.words import choice
from lem.records.work import WORKER_SEATS

type Role = Literal[
    "reviewer",
    "planner",
    "merger",
    "session",
    "builder",
    "tester",
    "writer",
    "brainstorm",
]


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem seat show`."""

    slug: str
    role: Role


def run(call: Call) -> seating.Shown:
    """The seat in use for the task's role; the brainstorm's with its fallback and their Codex
    lines, a worker's as its lead starts it, with its agent file and the origin of its model
    and effort, and the planner's with a Codex defender's line."""
    bound = here.local(place.folder())
    if call.role == "brainstorm":
        return seats.brainstorm_seat(bound, call.slug)
    if call.role == "planner":
        return pair_seat.planner_seat(bound, call.slug)
    if call.role in WORKER_SEATS:
        return seats.worker_seat(bound, call.slug, call.role)
    return seats.shown(bound, call.slug, call.role)


COMMAND = click.Command(
    "show",
    params=[
        click.Argument(["slug"]),
        click.Argument(["role"], type=choice(Role)),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="The seat in use for a task's role.",
)
