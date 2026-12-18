"""`lem task plan-waits`: hold a planned task for the owner's read (`model/task/plan_read.py`).

After `lem task planned`, check the plan on record and the lead's summary before the hold.
Refuse another hold, a missing summary, an open fence or more than 300 words outside closed
folds. Keep the summary as `plan-summary.md`. An optional explainer must be a plan page of this
task. A second call cannot change the page or add one to a plan already waiting.

The board's server sends the summary with Build and Drop in the task's Inbox thread, with the
plan and any page attached (`addons/inbox/summary.py`). Give the session one line with the
thread's address and where to type the answer. His build or drop ends the wait.
"""

from pathlib import Path

import click
import msgspec

from lem.app.tasks import plan_read
from lem.cli import place, thread
from lem.kernel.envelope import Envelope
from lem.model.owner import inbox_line
from lem.store import places


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem task plan-waits`."""

    slug: str
    summary: str
    explainer: str | None = None


def run(call: Call) -> Envelope:
    """Hold the task for the owner's read of its plan, and say its line with the thread's
    address."""
    space = places.workspace(place.folder())
    summary = Path(call.summary).resolve()
    waits = plan_read.waits(space, call.slug, summary, call.explainer)
    return Envelope(
        ok=True,
        outcome=msgspec.Raw(msgspec.json.encode(waits)),
        say=inbox_line.plan(call.slug, thread.link(space, call.slug)),
    )


COMMAND = click.Command(
    "plan-waits",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--summary"],
            required=True,
            help=(
                "the lead's summary of the plan: what it builds, its number of tasks, whether "
                "it gets the full review, a chart where it branches; 300 words at most"
            ),
        ),
        click.Option(
            ["--explainer"],
            help=(
                "the explainer page of the plan, the name lem task explainer printed "
                "(plan-N.html); optional: with none, the plan waits for the owner with no page"
            ),
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="The committed plan waits for the owner's read, in the task's thread of his Inbox.",
)
