"""`lem use`: which Lem this Mac runs, the release or Lem's own build of `main`.

    lem use [main|release]

`lem use main` makes Lem's own clone of its repository in Lem's home folder when it is not
there, moves its build of `main` to the tip of `origin/main`, and switches this Mac to it.
`lem use release` switches this Mac to the Homebrew release. After either, the board server is
brought in line in this process (`board.py`). `lem use` alone says which of the two runs. The
launcher keeps `lem use` in the installed app and the guard lets it answer whatever the
versions, so the way back works while the build of `main` faults. The main checkout of a
repository is never read or moved.
"""

import os
from typing import TYPE_CHECKING, Literal

import click
import msgspec

from lem.app.main_build import use as using
from lem.cli import place
from lem.cli.use import board
from lem.cli.words import choice
from lem.hooks import switch
from lem.kernel.envelope import Envelope

if TYPE_CHECKING:
    from lem.app.main_build.use import Used

type Which = Literal["main", "release"]

GAP = "a-whole-record-write-of-the-release-before-drops-the-keys-it-does-not-know.md"
BACKLOG = f"docs/backlog/{GAP}"
# What the way back can do to the open tasks (decision 7 of the plan fresh-lem-after-each-merge).
BACK = (
    "A record of an open task that the release cannot read waits for that task's own session "
    "to repair it (skills/lem/stages/record.md); a key that main added to a record the release "
    f"reads goes at the release's next save of that record ({BACKLOG})."
)


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem use`."""

    which: Which | None = None


def run(call: Call) -> Envelope:
    """Switch this Mac to the Lem `call` names and bring the board server in line, or say
    which runs."""
    if call.which == switch.MAIN:
        used = using.to_main(os.environ)
        line = board.ensured(place.folder(), os.environ)
        return enveloped(used, line, said(used))
    if call.which == switch.RELEASE:
        used = using.to_release(os.environ)
        line = board.ensured(place.folder(), os.environ)
        return enveloped(used, line, f"{said(used)} {BACK}")
    now = using.which(os.environ)
    return enveloped(now, None, said(now))


def said(used: Used) -> str:
    """The owner's line of which Lem this Mac runs."""
    if used.runs == switch.MAIN:
        commit = used.commit or "unknown"
        return f"This Mac runs Lem's own build of main, commit {commit}."
    return "This Mac runs the Homebrew release of Lem."


def enveloped(used: Used, line: str | None, say: str) -> Envelope:
    """The envelope of `lem use`: which Lem runs, what the board server said after it when
    `line` names that, and the owner's line."""
    if line is not None:
        used = msgspec.structs.replace(used, board=line)
        say = f"{say} After it, {line}."
    encoded = msgspec.Raw(msgspec.json.encode(used))
    return Envelope(ok=True, outcome=encoded, say=say)


COMMAND = click.Command(
    "use",
    params=[click.Argument(["which"], required=False, type=choice(Which))],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help=(
        "Run the Homebrew release of Lem on this Mac, or Lem's own build of main, which each "
        "merge of Lem moves; with no word, say which runs."
    ),
)
