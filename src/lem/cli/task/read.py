"""`lem task read`: record the read of a request: type, track and what comes next.

    lem task read SLUG --type T --why W --track small|full [--plan-only|--build] ...

The read replaces the fixed lines of a request (`type:`, `then:`, `careful:`, `after:`, the
owner's order); `--fits` says the owner's words fit one open task, `--someone-else` that someone
else wrote the request, and `--owner-wrote` that the owner did (`model/task/read.py`). A read
again keeps who wrote the request when it names neither, and the fit while it names the same
order and tasks (`model/task/read_again.py`); its careful topics are its own. `--plan-only` or
`--build` records the owner's answer to the stop after the plan, and a read with neither keeps the
record's stop; `--plan-only` is refused for a task that runs without him. Its `say` is the task's
first line.
"""

from typing import Literal

import click
import msgspec

from lem.app.tasks import shape as shaping
from lem.cli import place
from lem.cli.words import choice
from lem.kernel.envelope import Envelope
from lem.model.task.read import Queue, Wait
from lem.records.task import Shape

type Kind = Literal[
    "feat", "fix", "docs", "refactor", "perf", "test", "chore", "question"
]
type Track = Literal["small", "full"]
type Then = Literal["interview", "fast", "lead", "investigation"]


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem task read`."""

    slug: str
    kind: Kind
    why: str
    track: Track
    careful: tuple[str, ...] = ()
    then: Then | None = None
    order: str | None = None
    after: tuple[str, ...] = ()
    wait: Wait | None = None
    question: str | None = None
    fits: bool = False
    someone_else: bool | None = None
    plan_only: bool | None = None


def run(call: Call) -> Envelope:
    """Record the read of the request, its queue and its wait; say the first line."""
    shape = Shape(
        type=call.kind,
        why=call.why,
        track=call.track,
        careful=call.careful,
        then=call.then,
        fits=call.fits,
        someone_else=bool(call.someone_else),
    )
    queue = Queue(
        after=call.after,
        order=call.order,
        wait=call.wait,
        question=call.question,
        stop=call.plan_only,
    )
    record = shaping.shaped(
        place.folder(), call.slug, shape, queue, owner_wrote=call.someone_else is False
    )
    outcome = msgspec.Raw(msgspec.json.encode(record.task.shape))
    say = record.task.shape.first_line if record.task.shape else None
    return Envelope(ok=True, outcome=outcome, say=say)


COMMAND = click.Command(
    "read",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--type", "kind"],
            required=True,
            type=choice(Kind),
            help="the type of the change",
        ),
        click.Option(
            ["--why"], required=True, help="why it is of that type, in one line"
        ),
        click.Option(
            ["--track"],
            required=True,
            type=choice(Track),
            help="the fast track or the standard track",
        ),
        click.Option(
            ["--careful"], multiple=True, help="a topic that needs care, once for each"
        ),
        click.Option(["--then"], type=choice(Then), help="what comes next"),
        click.Option(["--order"], help="the owner's order, in his words"),
        click.Option(
            ["--after"],
            multiple=True,
            help="a task this one waits for, once for each; it waits for all of them",
        ),
        click.Option(["--wait"], type=choice(Wait), help="what waits for the owner"),
        click.Option(
            ["--question"],
            help=(
                "with --wait request: the read's one question, or with --order and no "
                "--after: the question on the order; on one line, the guess first; the "
                "hold's line keeps it"
            ),
        ),
        click.Option(
            ["--fits"],
            is_flag=True,
            help=(
                "the owner's words fit the one open task --after names; a read again "
                "with the same --order and --after keeps it"
            ),
        ),
        click.Option(
            ["--someone-else/--owner-wrote"],
            default=None,
            help=(
                "someone else wrote the request, and its criterion waits for the owner's "
                "yes; or the owner wrote it. A read again that names neither keeps the "
                "read before"
            ),
        ),
        click.Option(
            ["--plan-only/--build", "plan_only"],
            default=None,
            help=(
                "the owner's answer to the stop after the plan: the lead stops at the plan "
                "for his read, or builds after it. A read with neither keeps the stop as it is"
            ),
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="Record the read of a request: type, track and what comes next.",
)
