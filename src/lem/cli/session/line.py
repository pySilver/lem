"""`lem session line`: a line of an open that waits for the owner, put on the board or taken off.

    lem session line SLUG --order NAME [--off]
    lem session line TICKET --ask [--off]
    lem session line --off

The opener runs it before `lem task open`, so it needs no task on record. `--order NAME` writes
"Which task is NAME? Name the task, or say no order." for the request SLUG, one for each name an
`--auto` open's order names and no task has; `--ask` writes the ask in his words for a ticket in
a project with no tracker. Each prints the line the session asks (`line`) and whether it is on
record for the caller's pane (`recorded`), and takes off the lines of the earlier steps of the
open in that pane. With `--off` the line of that kind and name is taken off at his answer to it;
a bare `--off` takes every line of the caller's pane off, when he drops the request or its open
refuses for good (`app/sessions/open_line.py`).
"""

import os
from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.sessions import here, open_line
from lem.cli import place
from lem.records.open_lines import LineOf

if TYPE_CHECKING:
    from lem.records.open_lines import LineKind


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem session line`."""

    request: str | None = None
    order: str | None = None
    ask: bool = False
    off: bool = False


def run(call: Call) -> open_line.Lined:
    """Write the line, or take lines off, for the caller's pane."""
    asked = asked_of(call)
    if not call.off and asked is None:
        raise wrong("give --order NAME or --ask, or a bare --off")
    bound = here.bound(place.folder())
    if call.off or asked is None:
        return open_line.taken_off(bound, asked, os.environ)
    return open_line.written(bound, asked, os.environ)


def asked_of(call: Call) -> LineOf | None:
    """The line the call names; None for a bare `--off`. A kind with no request and a request
    with no kind are wrong syntax."""
    kind = kind_of(call)
    request = (call.request or "").strip()
    if kind is None:
        if request:
            raise wrong("a request takes --order NAME or --ask")
        return None
    if not request:
        raise wrong(
            f"--{kind} takes the request: the slug for --order, the ticket for --ask"
        )
    order = None if call.order is None else call.order.strip()
    return LineOf(kind=kind, request=request, order=order)


def kind_of(call: Call) -> LineKind | None:
    """The kind of line the call names: `order` with a name, `ask`, or None; both kinds, and
    an empty name, are wrong syntax."""
    if call.order is None:
        return "ask" if call.ask else None
    if call.ask:
        raise wrong("give --order NAME or --ask, not both")
    if not call.order.strip():
        raise wrong("--order takes the name in the owner's words, and it is empty")
    return "order"


def wrong(why: str) -> click.UsageError:
    """A wrong call of `lem session line`, which Click says on standard error with exit 2."""
    return click.UsageError(why, click.get_current_context())


COMMAND = click.Command(
    "line",
    params=[
        click.Argument(["request"], required=False),
        click.Option(
            ["--order"],
            help="the name an order of the ask names that no task has, in the owner's words",
        ),
        click.Option(
            ["--ask"],
            is_flag=True,
            help="the ask in the owner's words, for a ticket in a project with no tracker",
        ),
        click.Option(
            ["--off"],
            is_flag=True,
            help="take the line off; bare, take every line of this pane off",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="A line of an open that waits for the owner: put it on the board, or take it off.",
)
