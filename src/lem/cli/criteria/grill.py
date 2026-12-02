"""`lem criteria grill`: the grilling of the criteria against the code, before the owner's yes.

    lem criteria grill SLUG start
    lem criteria grill SLUG done --seat NAME --file ANSWER
    lem criteria grill SLUG failed --seat NAME --why WHY
    lem criteria grill SLUG wait

The one writer of a grilling (`stages/interview.md`, step 5). `start` reads `criteria.md` of the
task's folder, writes the brief, and gives each agent to start with its answer file. `done`
keeps one agent's obstacles and short view from its answer, in the form of
`skills/lem/prompts/grilling.md`, and refuses an answer with a part missing. `failed` keeps why
an agent gave no answer, and gives the fallback seat to start in its place when one can. `wait`
ends when every agent ended or failed, or at the bound, when it writes the cut; it then gives
what `lem criteria grilled` gives.
"""

import time
from types import MappingProxyType
from typing import TYPE_CHECKING, Literal

import click
import msgspec

from lem.app.criteria import grill_done, grill_fail, grill_start, grill_wait
from lem.cli import place
from lem.cli.checks import Given, counted
from lem.cli.words import choice

if TYPE_CHECKING:
    from lem.model.criteria.grill_lines import Told
    from lem.records.grilling import Grill

type Moment = Literal["start", "done", "failed", "wait"]
# The options each moment takes, by their names in the call, and only it.
TAKES = MappingProxyType({"done": ("seat", "answer"), "failed": ("seat", "why")})
OPTIONS = ("seat", "answer", "why")
FORM = "`lem criteria grill --help` gives the options of each moment"


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem criteria grill`."""

    slug: str
    moment: Moment
    seat: str | None = None
    answer: str | None = None
    why: str | None = None


def run(call: Call) -> grill_start.Started | Grill | grill_fail.Failed | Told:
    """Start the grilling, keep an agent's end or failure, or wait for it."""
    folder = place.folder()
    if call.moment == "start":
        return grill_start.started(folder, call.slug)
    if call.moment == "wait":
        return grill_wait.waited(folder, call.slug, time.sleep)
    seat = call.seat or ""
    if call.moment == "done":
        return grill_done.ended(folder, call.slug, seat, call.answer or "")
    return grill_fail.failed(folder, call.slug, seat, call.why or "")


def fitted(given: Given) -> Given:
    """Refuse a moment without its options, with options it does not take, or a `--why`
    that says nothing."""
    takes = TAKES.get(str(given["moment"]), ())
    whole = counted(given, takes) == len(takes) == counted(given, OPTIONS)
    said = str(given["why"] or "x").strip()
    if not whole or not said:
        raise click.UsageError(FORM, click.get_current_context())
    return given


COMMAND = click.Command(
    "grill",
    params=[
        click.Argument(["slug"]),
        click.Argument(["moment"], type=choice(Moment)),
        click.Option(["--seat"], help="the name of the agent, as start gave it"),
        click.Option(["--file", "answer"], help="the agent's answer, word for word"),
        click.Option(["--why"], help="what stopped the agent, in one line"),
    ],
    callback=lambda **given: run(msgspec.convert(fitted(given), Call)),
    help=(
        "The grilling of the criteria against the code before the owner's yes: its start, "
        "each agent's end or failure, and the wait for it."
    ),
)
