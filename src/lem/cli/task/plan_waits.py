"""`lem task plan-waits`: the committed plan waits for the owner's read.

    lem task plan-waits SLUG --summary FILE --explainer NAME

The lead runs it when it stops after the plan (the task's record says `plan_only`, which the open
of a plan only sets, and the owner's "go alone, plan only" of Lem 0.4.26 set), after `lem task
planned`: the task
stays `planned`, held for the owner with the line `the owner reads the plan`
(`model/task/plan_read.py`). FILE is the lead's summary of the plan: what it builds, its number
of tasks, whether it gets the full review before the merge, and a chart where it branches, in
300 words at most outside its closed folds and with no code fence left open; it is copied as
`plan-summary.md` of the task's folder, and a summary that is not there, too long or open is
refused before the hold. The board's server sends the task's thread in his Inbox one message:
the line of the explainer page and the summary's first paragraph, then Build and Drop, then the
rest of the summary, with the plan attached (`addons/inbox/summary.py`); his `lem task build` or
his drop ends the wait. NAME is the explainer page of the plan, the name `lem task explainer`
printed: the hold names it, the server's message attaches it, and a stop without a page of
the kind `plan` in the task's folder is refused (`explainer-missing`); a plan that waits already
keeps the first page it took, and refuses another (`explainer-taken`). With no page and the skill
that makes it not installed, the task is blocked instead, and the command prints `blocked: true`.
Its `say` is the one line the session shows: the plan that waits, the board's address of the
task's thread, and that he may type his answer in the session; or the block and its fix. Refused
for a task that is not planned with its plan on record, and for one that another hold keeps.
"""

from pathlib import Path

import click
import msgspec

from lem.app.tasks import plan_read
from lem.cli import place, thread
from lem.kernel.envelope import Envelope
from lem.model.owner import inbox_line
from lem.model.task import stop_pages
from lem.records.holds import Blocked
from lem.store import places


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem task plan-waits`."""

    slug: str
    summary: str
    explainer: str | None = None


def run(call: Call) -> Envelope:
    """Hold the task for the owner's read of its plan, and say its line with the thread's
    address; or block the task, and say the block."""
    space = places.workspace(place.folder())
    summary = Path(call.summary).resolve()
    waits = plan_read.waits(space, call.slug, summary, call.explainer)
    if isinstance(waits.hold, Blocked):
        said = stop_pages.said(call.slug, waits.hold)
    else:
        said = inbox_line.plan(call.slug, thread.link(space, call.slug))
    return Envelope(
        ok=True,
        outcome=msgspec.Raw(msgspec.json.encode(waits)),
        say=said,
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
                "(plan-N.html); refused without it, unless the skill that makes it is "
                "missing, which blocks the task"
            ),
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="The committed plan waits for the owner's read, in the task's thread of his Inbox.",
)
