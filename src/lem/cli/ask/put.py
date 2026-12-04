"""`lem ask put`: put a question to the owner, written once as Markdown.

    lem ask put SLUG --file FILE [--replaces QUESTION_ID]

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
"""

import os
from pathlib import Path

import click
import msgspec

from lem.app.asks import inbox, put, recorded
from lem.cli import place

# The variable Claude Code sets in each command its session runs: the session's id.
SESSION = "CLAUDE_CODE_SESSION_ID"


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem ask put`."""

    slug: str
    path: str
    replaces: str | None = None


def run(call: Call) -> put.Put:
    """Check the ask, write it once, and send it to the task's Inbox thread."""
    folder = place.folder()
    asked = recorded.Asked(
        path=Path(call.path).resolve(),
        replaces=call.replaces,
        claude=os.environ.get(SESSION),
    )
    return put.put(folder, call.slug, asked, inbox.bound(folder, os.environ))


COMMAND = click.Command(
    "put",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--file", "path"],
            required=True,
            help="the ask: Markdown with Plannotator's question blocks",
        ),
        click.Option(
            ["--replaces"],
            help="the id of an open card question of the release before that it asks again",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="Put a question to the owner: check it, record it, and send it to the task's Inbox.",
)
