"""`lem decisions criterion`: log the change of one criterion in the build.

    lem decisions criterion SLUG (--changed N|--added N|--removed N) --why WHY ... [--typed]
        [--explainer NAME]

N is the criterion's number in the criteria as they stand after every earlier change (`lem
decisions changes SLUG` gives them); `--was` and `--now` are its whole text, its sentence and the
steps of its case, word for word. `--decision` names the decision of the record that led to the
change; without one, `--by lead` is the lead's own change and `--by personas` the personas' clear
pick, with `--said`.

When `--decision` is the owner's help on a breaker, the same write records Lem's ask of his one
Yes or No on the change: `Before: WAS. After: NOW. Yes or No?`. With `--typed`, his help was typed
in the task's session, and the ask waits there, with the line `say` gives; else it goes to the
task's thread in his Inbox, which must run, also while the task runs without him. His Yes
keeps the change; his No records it back in the write of his answer. When the approval keeps a
chart under the criterion, or its text before or after holds a picture, a table or a chart, the
ask is a page that shows them under its question, and `--explainer NAME` names the explainer page
the session made for it and kept with `lem task explainer`; without one the command is refused
(`explainer-missing`) and writes nothing.
"""

import os
from typing import Literal

import click
import msgspec

from lem.app.asks import inbox
from lem.app.asks.change_put import Asking
from lem.app.decisions import criterion
from lem.cli import board_bases, place
from lem.cli.checks import exactly_one
from lem.cli.words import choice
from lem.kernel.envelope import Envelope
from lem.model.decisions.criterion import Asked

# The variable Claude Code sets in each command its session runs: the session's id.
SESSION = "CLAUDE_CODE_SESSION_ID"

type By = Literal["lead", "personas"]


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem decisions criterion`."""

    slug: str
    changed: int | None = None
    added: int | None = None
    removed: int | None = None
    was: str | None = None
    now: str | None = None
    why: str
    decision: int | None = None
    by: By | None = None
    said: str | None = None
    typed: bool = False
    explainer: str | None = None


def asked_of(call: Call) -> Asked:
    """The change the words give."""
    if call.changed is not None:
        how, number = "changed", call.changed
    elif call.added is not None:
        how, number = "added", call.added
    else:
        how, number = "removed", call.removed or 0
    return Asked(
        how=how,
        number=number,
        was=call.was,
        now=call.now,
        why=call.why,
        decision=call.decision,
        by=call.by,
        said=call.said,
    )


def run(call: Call) -> criterion.Criteria | Envelope:
    """Write the change, and give the criteria as they stand after it; with the line the
    session says of the owner's Yes or No when his help on a breaker led to it."""
    folder = place.folder()
    asking = Asking(
        typed=call.typed,
        claude=os.environ.get(SESSION),
        explainer=board_bases.named_of(folder, call.explainer),
    )
    bound = inbox.bound(folder, os.environ)
    made = criterion.recorded(folder, call.slug, asked_of(call), (asking, bound))
    if made.say is None:
        return made
    return Envelope(
        ok=True, outcome=msgspec.Raw(msgspec.json.encode(made)), say=made.say
    )


COMMAND = click.Command(
    "criterion",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--changed"],
            type=click.INT,
            help="criterion N changed: --was before, --now after",
        ),
        click.Option(
            ["--added"],
            type=click.INT,
            help="a criterion added at number N, with --now its text",
        ),
        click.Option(
            ["--removed"],
            type=click.INT,
            help="criterion N leaves the criteria, with --was its text",
        ),
        click.Option(
            ["--was"], help="the criterion's text before the change, word for word"
        ),
        click.Option(
            ["--now"], help="the criterion's text after the change, word for word"
        ),
        click.Option(
            ["--why"], required=True, help="why the criterion changed, in one sentence"
        ),
        click.Option(
            ["--decision"],
            type=click.INT,
            help="the decision of the record that led to the change",
        ),
        click.Option(
            ["--by"], type=choice(By), help="who changed it, when no decision did"
        ),
        click.Option(
            ["--said"], help="with --by personas: who answered and what each picked"
        ),
        click.Option(
            ["--typed"],
            is_flag=True,
            help=(
                "with --decision the owner's help on a breaker: he typed it in the task's "
                "session, where his Yes or No on the change waits"
            ),
        ),
        click.Option(
            ["--explainer"],
            help=(
                "with --decision the owner's help on a breaker: the explainer page that lem "
                "task explainer kept for his Yes or No, when the criterion has a chart on "
                "record or its text holds a picture, a table or a chart"
            ),
        ),
    ],
    callback=lambda **given: run(
        msgspec.convert(exactly_one(given, "changed", "added", "removed"), Call)
    ),
    help="Log the change of one criterion in the build.",
)
