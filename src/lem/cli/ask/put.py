"""`lem ask put`: put a question to the owner, written once as Markdown.

    lem ask put SLUG --file FILE [--explainer NAME] [--mockup NAME] [--replaces QUESTION_ID]
    lem ask put SLUG --criteria [--cards FILE] [--explainer NAME] [--mockup NAME]

FILE is the ask in Plannotator's own form (`plannotator inbox --help`, "Asking the reviewer
questions"): a first heading of its own, then one question block or more (`:::question`,
`:::question-multi`, `:::question-text`), each closed by `:::`, with its question as its first
line, and each choice question with two options or more and one `Recommended:` line, the
session's guess. A choice question of a page whose options are not a bare Yes and No also holds,
inside its block, a line of context after its question, a story of one run in two numbered steps
or more, each option as `- [ ] LABEL — pro: ...; cost: ...`, and a `Why:` line for its guess; a
block that lacks one is refused by its number (`question 2: no pros and cons`). Past the owner's
yes a page that is no talk's also holds the agreed outcome (`Agreed: ...`), a numbered case, what
he would see with each option, and `Holds up:` or `Stopped:` in each block. Outside its closed
folds an ask holds 100 words at most for its frame (its text before its first question and after
its last) and 120 for each question, a chart just above a question counted to it (unmeasured
estimates).

Lem checks the file, tells its kind from its parts (a line: one bare Yes and No, or one question
in words, with nothing that draws; a page: every other file), copies it with its pictures to
`ask/ID/question.md` of the task's folder, and records it with its idempotency key in its one
place, which the moment decides. In a talk (the task runs with the owner, and his request, his
order, its interview or its criteria wait for his answer) a line waits in the task's session
alone: nothing is sent, no Inbox need run, and `say` is the line's question. A page of a talk is
sent to the task's thread in the Plannotator Inbox, as the session that runs it, and `say` is one
line with the thread's link and the `lem ask page` line that shows the thread over the session,
with none of its questions. Every other ask is sent to the task's thread in the Plannotator Inbox
alone, as the session that runs it, and `say` is one line with the questions, the thread's link
and "or type your answer here". With no Inbox that runs, an ask for the Inbox is refused, and
nothing is written.
`--replaces` names an open card question of the release before that this ask asks again.

`--explainer NAME` is the explainer page the task's session made for the ask and kept with
`lem task explainer`, by the name that command printed. Only an approval needs one: the criteria's
page of the standard track is refused without it (`explainer-missing`). An ask of `--file` needs
none, and goes as a page when it names one, whatever its file holds. An ask that names a page whose
file is not there is refused (`explainer-missing`).
The stored question holds one line under its title, "Explainer:" with the board's link (its address
at the Mac for an ask in the session, on the tailnet for the Inbox) and the page's absolute path; an
ask of the Inbox attaches the page.

`--mockup NAME` is a version of the mockup the owner tries before his criteria, `mockup-N.html` at
the top of the task's folder, with made-up data and the words "Mockup, not the product" on it, at
most 2,097,152 bytes; a version of another name, or one that is not there, past that size or with
no such words, is refused, and nothing is written. With `--file`, FILE then holds one
`:::question` block, "Is the mockup right?", whose options are `Change it`, `It is right` and
`Cancel the task`. The ask is a page, a talk's page in a talk, and its Inbox message attaches the
version. His pick there is his answer, with his notes beside it; his words with no pick are read
by the session, which takes them with `lem ask took --pick` (his notes are "Change it"), and Lem
withdraws the question the Inbox still holds open then; a pick of "Change it" with no note is no
answer. The ask of the next version is refused while the one before still waits
(`mockup-waits`), or while his reply after its answer is unread (`mockup-reply-unread`).

`--criteria`: Lem writes the ask itself, for the criteria that wait for the owner's yes, the
decision first: one question with Yes and No, bound to the wait's own question, with Lem's line
that a note naming a criterion is a No and, when they are asked again after his No, his note
inside it; the one line of the personas' read or of its skip; the task's `criteria.md` whole as
the Inbox draws it, each change of his marked in place; the session's cards; and his directions,
the personas' own words and the grilling in closed folds. With `--mockup NAME`, the version he
approved: its page opens the explainer, then that version, then the questions, which hold the
line "Press Esc, then click the mockup" under their title first, since the review opens in
Annotate mode, and an ask of the Inbox attaches the version beside the explainer. A line, the
fast track's one criterion, holds the criteria and the bare question; a page holds the standard
track's set. In a
talk it waits in the session alone, with no copy attached; otherwise it goes to the Inbox with a
copy of the criteria attached. `--cards FILE` is the session's cards, Markdown with no `:::`
line: each card a `### Criterion N: DOUBT` or `### Obstacle K: PLACE stops criterion N` section
with a `Lem's read:` line, 80 words at most, and the text outside the cards 150 at most; when a
grilling read this text, one line `Code check: Reachable as written` or `Code check: One obstacle
stops criterion N: PLACE`, and otherwise none, since Lem writes its own; and a
`## Left out / taken as given` list. A read of this text that flagged or split a criterion
refuses the ask without its card; a grilling of this text refuses it without the code check's
line, and without a card for each obstacle that line names. His answer is recorded by
`lem criteria approve` or `change --typed` with `--question`.

In a task that runs without the owner (the key `--auto` or the night opened it, or it went alone
by his word on the release before), the ask is refused, and nothing is sent or written: the
session decides each question from the project's settings and notes and logs it with `lem
decisions log SLUG --by lem`. The criteria's ask is refused there too, but in a night's task,
whose criteria keep the night's rule; either way the session approves them with `lem criteria
approve SLUG --file FILE --alone` and asks nothing.
"""

import os
from pathlib import Path

import click
import msgspec

from lem.app.asks import criteria_ask, criteria_put, inbox, put, recorded
from lem.app.sessions import identity
from lem.cli import board_bases, place
from lem.cli.checks import Given, exactly_one


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem ask put`."""

    slug: str
    path: str | None = None
    replaces: str | None = None
    criteria: bool = False
    cards: str | None = None
    explainer: str | None = None
    mockup: str | None = None


def given_of(folder: Path, call: Call) -> criteria_ask.Given:
    """What the call gives beside the criteria: its cards, its explainer and the version of
    the mockup the owner approved."""
    cards = Path(call.cards).resolve() if call.cards else None
    return criteria_ask.Given(
        cards=cards,
        explainer=board_bases.named_of(folder, call.explainer),
        mockup=call.mockup,
    )


def run(call: Call) -> put.Put:
    """Check the ask, write it once in its place, and send it when that is the Inbox."""
    folder = place.folder()
    claude = identity.current(os.environ)
    bound = inbox.bound(folder, os.environ)
    if call.criteria:
        return criteria_put.put(
            folder, call.slug, claude, bound, given_of(folder, call)
        )
    named = board_bases.named_of(folder, call.explainer)
    asked = recorded.Asked(
        path=Path(call.path or "").resolve(),
        replaces=call.replaces,
        claude=claude,
        explainer=named,
        mockup=call.mockup,
    )
    return put.put(folder, call.slug, asked, bound)


def fitted(given: Given) -> Given:
    """Refuse a call that gives both a file and the criteria, or neither, `--replaces` with
    the criteria, or `--cards` without them."""
    exactly_one(given, "path", "criteria")
    criteria = given["criteria"]
    said = None
    if criteria and given["replaces"] is not None:
        said = "--replaces goes with --file: the criteria's ask replaces no card"
    if not criteria and given["cards"] is not None:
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
                "doubt and each obstacle the code check's line names, with that line"
            ),
        ),
        click.Option(
            ["--explainer"],
            help=(
                "the explainer page of the ask, the name lem task explainer printed; the "
                "criteria's page needs one, and an ask of --file that names one is a page"
            ),
        ),
        click.Option(
            ["--mockup"],
            help=(
                "the version of the mockup the ask shows, mockup-N.html at the top of the "
                'task\'s folder, marked "Mockup, not the product"; with --criteria, the one '
                "the owner approved"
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
        "session for a line or the criteria of a talk or else the task's Inbox, and send it "
        "there when that is the Inbox."
    ),
)
