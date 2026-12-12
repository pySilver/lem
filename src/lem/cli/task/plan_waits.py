"""`lem task plan-waits`: the committed plan waits for the owner's read.

    lem task plan-waits SLUG --summary FILE [--explainer NAME]

The lead runs it when it stops after the plan (the task's record says `plan_only`, which the open
of a plan only sets, and the owner's "go alone, plan only" of Lem 0.4.26 set), after `lem task
planned`: the task
stays `planned`, held for the owner with the line `the owner reads the plan`
(`model/task/plan_read.py`). FILE is the lead's summary of the plan: what it builds, its number
of tasks, whether it gets the full review before the merge, and a chart where it branches, in
300 words at most outside its closed folds and with no code fence left open; it is copied as
`plan-summary.md` of the task's folder, and a summary that is not there, too long or open is
refused before the hold. The board's server sends the task's thread in his Inbox one message:
the line of the explainer page, when the hold names one, and the summary's first paragraph, then
Build and Drop, then the rest of the summary, with the plan attached (`addons/inbox/summary.py`);
his `lem task build` or his drop ends the wait. NAME, optional, is the explainer page of the
plan, the name `lem task explainer` printed: the hold names it, the server's message attaches it,
and a name that is not a page of the kind `plan` in the task's folder is refused
(`explainer-missing`). With no NAME, the plan waits with no page, whether the skill that makes one
is installed or not. A plan that waits already keeps the page it took, or none, and refuses
another (`explainer-taken`). Its `say` is the one line the session shows: the plan that waits,
the board's address of the task's thread, and that he may type his answer in the session.
Refused for a task that is not planned with its plan on record, and for one that another hold
keeps.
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
