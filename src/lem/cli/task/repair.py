"""`lem task repair`: the task's own session brings a record this Lem cannot read to the current
form, or the owner's go on lifts the block of a repair that lost a part of it.

    lem task repair SLUG --file FILE --why WHY [--blocked LINE]
    lem task repair SLUG --confirmed

FILE names the task, the release and the revision of the old body, and its changes, each a place
in the old body's JSON and the value it takes or its removal; a whole record only with
`--blocked`, over an old body whose JSON does not parse. The old body stays as
`task.json.unread-REVISION` in the task's folder, and the repair is a decision of Lem's with WHY
(`app/tasks/repair.py`). `--blocked LINE` holds the task blocked with LINE until the owner's go on,
which the session records with `--confirmed`.
"""

from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.tasks import repair
from lem.cli import place

if TYPE_CHECKING:
    from lem.cli.checks import Given

# The words of a repair, and those it needs.
REPAIRING = ("path", "why", "blocked")
NEEDED = frozenset(("path", "why"))


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem task repair`."""

    slug: str
    path: str | None = None
    why: str | None = None
    blocked: str | None = None
    confirmed: bool = False


def run(call: Call) -> repair.Repaired:
    """Repair the record, or lift the block of a repair on the owner's go on."""
    folder = place.folder()
    if call.path is None or call.why is None:
        return repair.confirmed(folder, call.slug)
    given = repair.Given(path=call.path, why=call.why, blocked=call.blocked)
    return repair.repaired(folder, call.slug, given)


def named(given: Given) -> frozenset[str]:
    """The words of a repair that the call gives."""
    return frozenset(one for one in REPAIRING if given[one] is not None)


def wrong(given: Given) -> str | None:
    """What is wrong with the words: `--confirmed` with a word of a repair, or a repair with
    no file or no reason; None when nothing is."""
    words = named(given)
    if given["confirmed"]:
        return "--confirmed takes no --file, --why or --blocked" if words else None
    if not NEEDED.issubset(words):
        return "a repair needs --file FILE and --why WHY, or --confirmed alone"
    return None


def fitted(given: Given) -> Given:
    """Refuse words that fit neither form of the command."""
    said = wrong(given)
    if said is not None:
        raise click.UsageError(said, click.get_current_context())
    return given


COMMAND = click.Command(
    "repair",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--file", "path"],
            help="the repair: the old body's task, release and revision, and its changes",
        ),
        click.Option(["--why"], help="why the record changes, in plain words"),
        click.Option(
            ["--blocked"],
            help="what is lost: the task waits for the owner's go on with this line",
        ),
        click.Option(
            ["--confirmed"],
            is_flag=True,
            help="the owner's go on over a record repaired with a loss",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(fitted(given), Call)),
    help="Repair a task's record that this Lem cannot read, or lift its block on the "
    "owner's go on.",
)
