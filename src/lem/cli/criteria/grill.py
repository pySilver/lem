"""`lem criteria grill`: the grilling of the criteria against the code, before the owner's yes.

    lem criteria grill SLUG start
    lem criteria grill SLUG done --seat N --file ANSWER
    lem criteria grill SLUG done --seat N --why WHY [--stand-in]
    lem criteria grill SLUG wait

The one writer of a grilling (`stages/interview.md`, step 5). `start` reads `criteria.md` of the
task's folder, writes the brief, and gives each agent to start by its number, with its answer
file; with no seat that starts on this machine it writes nothing and says so. `done` ends the
agent N: with its answer, in the form of `skills/lem/prompts/grilling.md`, whose obstacles and
short view it keeps, or refuses with a part missing; or with why it gave none (one that did not
end in time is one). `--stand-in` asks for the fallback seat in its place, for an error the
agent reported while time was left, and prints it, or refuses. A closed
agent takes no second answer. `wait` only reads: it ends when every agent ended or at the bound,
and gives what `lem criteria grilled` gives, the agents still open and whether the bound passed.
"""

import time
from typing import Literal

import click
import msgspec

from lem.app.criteria import grill_done, grill_start, grill_wait
from lem.cli import place
from lem.cli.checks import Given, counted
from lem.cli.words import choice

type Moment = Literal["start", "done", "wait"]
FORM = (
    "done takes --seat and one of --file and --why, which says something, and --stand-in "
    "only with --why; start and wait take none of them"
)
OPTIONS = ("seat", "answer", "why")


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem criteria grill`."""

    slug: str
    moment: Moment
    seat: int | None = None
    answer: str | None = None
    why: str | None = None
    stand_in: bool = False


def run(call: Call) -> grill_start.Started | grill_done.Done | grill_wait.Waited:
    """Start the grilling, end one of its agents, or wait for it."""
    folder = place.folder()
    if call.moment == "start":
        return grill_start.started(folder, call.slug)
    if call.moment == "wait":
        return grill_wait.waited(folder, call.slug, time.sleep)
    said = (call.answer, call.why, call.stand_in)
    return grill_done.ended(folder, call.slug, call.seat or 0, said)


def fitted(given: Given) -> Given:
    """Refuse `done` without its seat and one of its answer or why, a `--why` that says
    nothing, and `start` or `wait` with any of them."""
    done = given["moment"] == "done"
    whole = counted(given, OPTIONS) == 2 * int(done)
    seated = counted(given, ("seat",)) == int(done)
    said = str(given["why"] or "x").strip()
    asked = not given["stand_in"] or given["why"] is not None
    if not whole or not seated or not said or not asked:
        raise click.UsageError(FORM, click.get_current_context())
    return given


COMMAND = click.Command(
    "grill",
    params=[
        click.Argument(["slug"]),
        click.Argument(["moment"], type=choice(Moment)),
        click.Option(
            ["--seat"], type=click.INT, help="the number of the agent, as start gave it"
        ),
        click.Option(["--file", "answer"], help="the agent's answer, word for word"),
        click.Option(["--why"], help="what stopped the agent, in one line"),
        click.Option(
            ["--stand-in"],
            is_flag=True,
            help="start the fallback in its place: an error it reported while time was left",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(fitted(given), Call)),
    help=(
        "The grilling of the criteria against the code before the owner's yes: its start, "
        "each agent's end, and the wait for it."
    ),
)
