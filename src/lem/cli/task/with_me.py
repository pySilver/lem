"""`lem task with-me`: the owner's "with me" on one task, or on a feature and its parts.

    lem task with-me SLUG

It ends his "go alone" on the task, also while he is busy: its questions come to him again. The
options Lem took before stay, and the merge stays his (`app/tasks/alone.py`).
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
    """The words of `lem task with-me`."""

    slug: str


def run(call: Call) -> Envelope:
    """The owner's "with me" on the task."""
    reach = alone_reach.bound(place.folder(), os.environ)
    word = Word(said="with-me", at=clock.now())
    done = alone.said(reach, call.slug, word)
    return here.enveloped(done, alone.line(call.slug, done))


COMMAND = click.Command(
    "with-me",
    params=[click.Argument(["slug"])],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="The owner's with me: the task asks him again; the merge stays his.",
)
