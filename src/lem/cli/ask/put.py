"""`lem ask put`: put a question to the owner, written once as Markdown.

Check the question blocks, keep the ask with its pictures and record its key in the one place it
waits. In a talk a bare Yes or No or one question in words waits in the terminal. A page goes to
the task's Inbox thread, which `lem ask page` shows over the session. Outside a talk even a line
goes to the Inbox. With no Inbox for an ask that needs it, write nothing.

`--criteria` writes the question for the wait that stands, with the personas' read and the cards
for doubts and obstacles. In a talk it stays in the session. The standard track needs an
explainer. A note naming a criterion is a No. A mockup takes a pick on its card, with a note for
Change it, before another version can go out.

A task that runs without the owner decides for itself. Only a night's task keeps the night's
rule for the criteria.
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
