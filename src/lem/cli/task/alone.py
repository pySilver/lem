"""`lem task alone`: the owner's "go alone" on one task, or on a feature and its parts.

    lem task alone SLUG [--plan-only]

From his word on, the task goes on without him: each question of it that waits for him is
withdrawn in his Inbox and takes its recommended option, logged as a decision of Lem's, and the
merge is his. `--plan-only` is his "go alone, plan only": the lead stops after the committed
plan. It works as "go alone" only on a task with no stop whose plan is committed, or on the fast
track; said again on a task with a stop, it keeps the stop. A later "go alone" with no
`--plan-only` clears the stop his "go alone, plan only" set, and the task runs to a pull request;
a stop he asked for when he opened the task stays (`app/tasks/alone.py`).
"""

import os
from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.sessions import here
from lem.app.tasks import alone, alone_reach
from lem.cli import place
from lem.kernel import clock
from lem.model.task.alone_word import Word

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem task alone`."""

    slug: str
    plan_only: bool = False


def run(call: Call) -> Envelope:
    """The owner's "go alone" on the task."""
    reach = alone_reach.bound(place.folder(), os.environ)
    word = Word(said="alone", at=clock.now(), plan_only=call.plan_only)
    done = alone.said(reach, call.slug, word)
    return here.enveloped(done, alone.line(call.slug, done))


COMMAND = click.Command(
    "alone",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--plan-only"],
            is_flag=True,
            help=(
                "the owner's go alone, plan only: the lead stops after the committed plan; it "
                "works as go alone only on a task with no stop whose plan is committed, or on "
                "the fast track, and said again on a task with a stop it keeps the stop"
            ),
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="The owner's go alone: the task goes on without him, and its merge is his.",
)
