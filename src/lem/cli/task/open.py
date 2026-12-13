"""`lem task open`: open a task: its record and its folder.

    lem task open SLUG --ask WORDS [--auto] [--ticket ID] [--branch B] [--image PATH] ...

The task opens `shaping`, or `queued` behind each `--after`; with `--auto` it runs without the
owner from its open to a pull request whose merge is his, as a night's task does; a ticket, a
backlog item and the dropped task `--from` names are claimed under the workspace lock, and a
part joins the feature `--part-of` names there (`app/tasks/open.py`). Once the record is made, the
lines of an open that waited in the caller's pane of agterm leave the board.
"""

import os

import click
import msgspec

from lem.app.tasks import open as opening
from lem.app.tasks.opening import Asked
from lem.cli import place


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem task open`."""

    slug: str
    ask: str
    ticket: str | None = None
    ticket_repo: str | None = None
    branch: str | None = None
    night: str | None = None
    after: tuple[str, ...] = ()
    plan_only: bool = False
    auto: bool = False
    backlog_item: str | None = None
    origin: str | None = None
    part_of: str | None = None
    images: tuple[str, ...] = ()


def run(call: Call) -> opening.Opened:
    """Open the task."""
    asked = msgspec.convert(call, Asked, from_attributes=True)
    return opening.opened(place.folder(), asked, os.environ)


COMMAND = click.Command(
    "open",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--ask"], required=True, help="the owner's words for this task, as given"
        ),
        click.Option(
            ["--ticket"],
            help="the tracker's ticket the ask came from: ABC-12, 42 or #42",
        ),
        click.Option(
            ["--ticket-repo"], help="with a GitHub issue: the repository of the issue"
        ),
        click.Option(
            ["--branch"], help="the branch the task takes, when it is not TYPE/SLUG"
        ),
        click.Option(["--night"], help="the night that opens the task, YYYY-MM-DD"),
        click.Option(
            ["--after"],
            multiple=True,
            help="a task this one waits for, once for each; it waits for all of them",
        ),
        click.Option(
            ["--plan-only"],
            is_flag=True,
            help="plan the task, and build nothing until the owner says",
        ),
        click.Option(
            ["--auto"],
            is_flag=True,
            help=(
                "run the task without the owner from its open to its pull request, whose "
                "merge stays the owner's; chosen once, at the open"
            ),
        ),
        click.Option(
            ["--item", "backlog_item"], help="the backlog item the task starts from"
        ),
        click.Option(
            ["--from", "origin"], help="the dropped task this one starts again from"
        ),
        click.Option(
            ["--image", "images"],
            multiple=True,
            help=(
                "a file of a picture the owner gave with the ask, once for each; it goes "
                "into the task's media folder, and the ask names it"
            ),
        ),
        click.Option(
            ["--part-of"],
            help=(
                "the feature this task is a part of: a queued task with its branch on "
                "origin, which then waits for this part too; the owner gives no --ticket "
                "with it"
            ),
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="Open a task: its record and its folder.",
)
