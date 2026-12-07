"""`lem ask put`: put a question to the owner, written once as Markdown.

    lem ask put SLUG --file FILE [--explainer NAME] [--replaces QUESTION_ID]
    lem ask put SLUG --criteria [--cards FILE] [--explainer NAME]

FILE is the ask in Plannotator's own form (`plannotator inbox --help`, "Asking the reviewer
questions"): a first heading of its own, then one question block or more (`:::question`,
`:::question-multi`, `:::question-text`), each closed by `:::`, with its question as its first
line, and each choice question with two options or more and one `Recommended:` line, the
session's guess. Past the owner's yes a page also holds the agreed outcome (`Agreed: ...`), a
numbered case, what he would see with each option, and `Holds up:` or `Stopped:` in each block.

Lem checks the file, tells its kind from its parts (a line: one bare Yes and No, or one question
in words, with nothing that draws; a page: every other file), copies it with its pictures to
`ask/ID/question.md` of the task's folder, and records it with its idempotency key in its one
place, which the moment decides. In a talk (the task runs with the owner, and his request, his
order, its interview or its criteria wait for his answer) the ask waits in the task's session
alone: nothing is sent, no Inbox need run, and `say` is the line's question or the `lem ask page`
line of its page. Otherwise it is sent to the task's thread in the Plannotator Inbox alone, as
the session that runs it, and `say` is one line with the questions, the thread's link and "or
type your answer here"; with no Inbox that runs it is refused, and nothing is written.
`--replaces` names an open card question of the release before that this ask asks again.

`--explainer NAME` is the explainer page the task's session made for the ask and kept with
`lem task explainer`, by the name that command printed. A page that reaches the owner, in a talk
or in the Inbox, is refused without one (`explainer-missing`), and so is an ask that names a page
whose file is not there; a line needs none, and an ask Lem takes for the owner is not checked.
The stored question holds one line under its title, "Explainer:" with the board's link (its
address at the Mac in a talk, on the tailnet for the Inbox) and the page's absolute path; an ask
of the Inbox attaches the page.

`--criteria`: Lem writes the ask itself, for the criteria that wait for the owner's yes, the
decision first: one question with Yes and No, bound to the wait's own question, with Lem's line
that a note naming a criterion is a No and, when they are asked again after his No, his note
inside it; the one line of the personas' read or of its skip; the task's `criteria.md` whole as
the Inbox draws it, each change of his marked in place; the session's cards; and his directions,
the personas' own words and the grilling in closed folds. A line, the fast track's one
criterion, holds the criteria and the bare question; a page holds the standard track's set. In a
talk it waits in the session alone, with no copy attached; otherwise it goes to the Inbox with a
copy of the criteria attached. `--cards FILE` is the session's cards, Markdown with no `:::`
line: each card a `### Criterion N: DOUBT` or `### Obstacle K: PLACE` section with a
`Lem's read:` line, 80 words at most, and the text outside the cards 150 at most. A read of this
text that flagged or split a criterion refuses the ask without its card, and so does an obstacle
of a grilling of this text. His answer is recorded by `lem criteria approve` or `change --typed`
with `--question`.

In a task that goes alone now, by the owner's word on it or his "busy", the ask is not sent and
not recorded: each question takes its recommended option as a decision of Lem's, and the result
gives the picks back; a question with no recommended option refuses the ask, for the session's
own guess with `lem decisions log SLUG --by lem`. The criteria's ask is refused there, unless
the criteria wait for the owner's yes under "busy": they take the personas' read and
`lem criteria approve SLUG --file FILE --alone`.
"""

import os
from pathlib import Path

import click
import msgspec

from lem.app.asks import (
    criteria_ask,
    criteria_put,
    explained,
    inbox,
    put,
    put_alone,
    recorded,
)
from lem.cli import board_bases, place
from lem.cli.checks import Given, exactly_one
from lem.store import places

# The variable Claude Code sets in each command its session runs: the session's id.
SESSION = "CLAUDE_CODE_SESSION_ID"


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem ask put`."""

    slug: str
    path: str | None = None
    replaces: str | None = None
    criteria: bool = False
    cards: str | None = None
    explainer: str | None = None


def named_of(folder: Path, call: Call) -> explained.Named:
    """The explainer the call names, with the board's base addresses of its link."""
    if call.explainer is None:
        return explained.NONE
    bases = board_bases.bases_of(places.workspace(folder))
    return explained.Named(name=call.explainer, bases=bases)


def given_of(folder: Path, call: Call) -> criteria_ask.Given:
    """What the call gives beside the criteria: its cards and its explainer."""
    cards = Path(call.cards).resolve() if call.cards else None
    return criteria_ask.Given(cards=cards, explainer=named_of(folder, call))


def run(call: Call) -> put.Put | put_alone.Took:
    """Check the ask, write it once in its place, and send it when that is the Inbox."""
    folder = place.folder()
    claude = os.environ.get(SESSION)
    bound = inbox.bound(folder, os.environ)
    if call.criteria:
        return criteria_put.put(
            folder, call.slug, claude, bound, given_of(folder, call)
        )
    named = named_of(folder, call)
    asked = recorded.Asked(
        path=Path(call.path or "").resolve(),
        replaces=call.replaces,
        claude=claude,
        explainer=named,
    )
    return put.put(folder, call.slug, asked, bound)


def fitted(given: Given) -> Given:
    """Refuse a call that gives both a file and the criteria, or neither, `--replaces` with
    the criteria, or `--cards` without them."""
    exactly_one(given, "path", "criteria")
    said = None
    if given["criteria"] and given["replaces"] is not None:
        said = "--replaces goes with --file: the criteria's ask replaces no card"
    if not given["criteria"] and given["cards"] is not None:
        said = (
            "--cards goes with --criteria: a session's own ask holds its parts itself"
        )
    if said is not None:
        raise click.UsageError(said, click.get_current_context())
    return given


COMMAND = click.Command(
    "put",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--file", "path"],
            help="the ask: Markdown with Plannotator's question blocks",
        ),
        click.Option(
            ["--criteria"],
            is_flag=True,
            help="ask the owner's yes to the criteria that wait for it",
        ),
        click.Option(
            ["--cards"],
            help=(
                "with --criteria: the session's cards, one for each criterion the personas "
                "doubt and each obstacle the code check found"
            ),
        ),
        click.Option(
            ["--explainer"],
            help=(
                "the explainer page of the ask, the name lem task explainer printed; a page "
                "that reaches the owner needs one"
            ),
        ),
        click.Option(
            ["--replaces"],
            help="the id of an open card question of the release before that it asks again",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(fitted(given), Call)),
    help=(
        "Put a question to the owner: check it, record it in its one place, the task's "
        "session in a talk or else the task's Inbox, and send it there when that is the Inbox."
    ),
)
