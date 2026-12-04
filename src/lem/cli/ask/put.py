"""`lem ask put`: put a question to the owner, written once as Markdown.

    lem ask put SLUG --file FILE [--replaces QUESTION_ID]
    lem ask put SLUG --criteria

FILE is the ask in Plannotator's own form (`plannotator inbox --help`, "Asking the reviewer
questions"): a first heading of its own, then one question block or more (`:::question`,
`:::question-multi`, `:::question-text`), each closed by `:::`, with its question as its first
line, and each choice question with two options or more and one `Recommended:` line, the
session's guess. Past the owner's yes a page also holds the agreed outcome (`Agreed: ...`), a
numbered case, what he would see with each option, and `Holds up:` or `Stopped:` in each block.

Lem checks the file, tells its kind from its parts (a line: one bare Yes and No, or one question
in words, with nothing that draws; a page: every other file), copies it with its pictures to
`ask/ID/question.md` of the task's folder, records it with its idempotency key, and sends it to
the task's thread in the Plannotator Inbox as the session that runs it. With no Inbox that runs
it is refused, and nothing is written. `--replaces` names an open card question of the release
before that this ask asks again.

`--criteria`: Lem writes the ask itself, for the criteria that wait for the owner's yes: the
task's `criteria.md` whole as the Inbox draws it, its grilling, and one question with Yes and No,
bound to the wait's own question; a line for the fast track's one criterion, a page for the
standard track's set. His answer is recorded by `lem criteria approve` or `change --typed` with
`--question`.
"""

import os
from pathlib import Path

import click
import msgspec

from lem.app.asks import criteria_put, inbox, put, recorded
from lem.cli import place
from lem.cli.checks import Given, exactly_one

# The variable Claude Code sets in each command its session runs: the session's id.
SESSION = "CLAUDE_CODE_SESSION_ID"


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem ask put`."""

    slug: str
    path: str | None = None
    replaces: str | None = None
    criteria: bool = False


def run(call: Call) -> put.Put:
    """Check the ask, write it once, and send it to the task's Inbox thread."""
    folder = place.folder()
    claude = os.environ.get(SESSION)
    bound = inbox.bound(folder, os.environ)
    if call.criteria:
        return criteria_put.put(folder, call.slug, claude, bound)
    asked = recorded.Asked(
        path=Path(call.path or "").resolve(), replaces=call.replaces, claude=claude
    )
    return put.put(folder, call.slug, asked, bound)


def fitted(given: Given) -> Given:
    """Refuse a call that gives both a file and the criteria, or neither, or `--replaces`
    with the criteria."""
    exactly_one(given, "path", "criteria")
    if given["criteria"] and given["replaces"] is not None:
        said = "--replaces goes with --file: the criteria's ask replaces no card"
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
            ["--replaces"],
            help="the id of an open card question of the release before that it asks again",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(fitted(given), Call)),
    help="Put a question to the owner: check it, record it, and send it to the task's Inbox.",
)
