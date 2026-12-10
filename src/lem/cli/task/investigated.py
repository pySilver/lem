"""`lem task investigated`: what the investigation of a bug or a question found.

    lem task investigated SLUG --kind fix|question --call CALL --line TEXT
        [--result R] [--where PATH:SYMBOL] [--reproduced|--not-reproduced]
        [--question TEXT]

The form of `main`'s `project.investigation_form`: a fix's call is `small`, `full`,
`not-a-bug` or `not-reproduced`, a question's is `answer`, and only a fix says whether the bug
was reproduced. A fix needs `--reproduced` or `--not-reproduced`, a plain cause (`small`,
`full`) its `--where`, and `not-reproduced` its `--question` (each try in a few words and the
one fact asked): it waits for one more fact from the owner, whose one place is the board's
server's message in his Inbox (`model/task/investigation.py`). Then its `say` is the one line
the session shows: the question, the board's address of the task's thread, and that he may type
his answer in the session. A task that asks him nothing holds nothing for it, and says nothing.
"""

from typing import TYPE_CHECKING, Literal

import click
import msgspec

from lem.app.tasks import investigated
from lem.cli import place, thread
from lem.cli.words import choice
from lem.kernel.envelope import Envelope
from lem.model.owner import inbox_line
from lem.model.task import fact
from lem.model.task.investigation import Findings
from lem.store import places

if TYPE_CHECKING:
    from lem.cli.checks import Given

type Kind = Literal["fix", "question"]
type Found = Literal["bug", "none", "question", "unreproduced"]
type Track = Literal["small", "full", "not-a-bug", "not-reproduced", "answer"]
# The calls of a question; every other call is a fix's.
ANSWERS = ("answer",)


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem task investigated`."""

    slug: str
    kind: Kind
    call: Track
    line: str
    found: Found | None = None
    where: str | None = None
    reproduced: bool | None = None
    question: str | None = None


def run(call: Call) -> Envelope:
    """Write what the investigation found; for a bug that was not reproduced in a task that
    waits for one more fact from the owner, say the line of its question with the thread's
    address."""
    space = places.workspace(place.folder())
    given = Findings(
        kind=call.kind,
        call=call.call,
        line=call.line,
        found=call.found,
        where=call.where,
        reproduced=call.reproduced,
        question=call.question,
    )
    found = investigated.investigated(space.state, call.slug, given)
    return Envelope(
        ok=True,
        outcome=msgspec.Raw(msgspec.json.encode(found)),
        say=asked_line(space, call) if fact_asked(space, call, found.call) else None,
    )


def fact_asked(space: places.Workspace, call: Call, found_call: str | None) -> bool:
    """Whether the findings asked the owner for one more fact: a bug not reproduced, in a task
    that waits for it."""
    return found_call == fact.UNREPRODUCED and investigated.waits_for_fact(
        space.state, call.slug
    )


def asked_line(space: places.Workspace, call: Call) -> str:
    """The one line of the question for one more fact, with the thread's address."""
    asked = fact.line_of(call.question)
    what = asked[:1].upper() + asked[1:]
    return inbox_line.line(what, call.slug, thread.link(space, call.slug))


def fitted(given: Given) -> Given:
    """Refuse a call that is not of its kind, and a question that says it reproduced."""
    question = given["kind"] == "question"
    if (given["call"] in ANSWERS) != question:
        why = "a fix's call is small, full, not-a-bug or not-reproduced; a question's is answer"
        raise click.UsageError(why, click.get_current_context())
    if question and given["reproduced"] is not None:
        why = "--reproduced and --not-reproduced are a fix's: a question reproduces nothing"
        raise click.UsageError(why, click.get_current_context())
    return given


COMMAND = click.Command(
    "investigated",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--kind"], required=True, type=choice(Kind), help="a fix or a question"
        ),
        click.Option(
            ["--call"],
            required=True,
            type=choice(Track),
            help="what comes next: a track for a fix, the answer for a question",
        ),
        click.Option(
            ["--line"],
            required=True,
            help="one line: the cause, the answer, or what was tried",
        ),
        click.Option(
            ["--result", "found"],
            type=choice(Found),
            help="what the investigation found",
        ),
        click.Option(["--where"], help="the cause's place, PATH:SYMBOL"),
        click.Option(
            ["--reproduced/--not-reproduced"],
            default=None,
            help="a fix: whether the bug was reproduced",
        ),
        click.Option(
            ["--question"],
            help=(
                "with --call not-reproduced: the one fact asked of the owner, after each "
                "try in a few words, on one line"
            ),
        ),
    ],
    callback=lambda **given: run(msgspec.convert(fitted(given), Call)),
    help="What the investigation of a bug or a question found.",
)
