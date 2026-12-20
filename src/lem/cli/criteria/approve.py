"""`lem criteria approve`: keep the criteria the owner saw, word for word, without test lines.

Check his yes against the newest ask (`cli/owner_word.py`): his sentence or Inbox pick after it
reached him, or the approval `lem ask page` kept. Refuse a different text, even without
`--shown` after a change. Answer the asks of that wait in the same write and close the page. A
second Yes to the same question gets its receipt again.

`--small` approves the fast track's first criterion in his name. `--read` freezes the first set
from a complete request after a clear read. `--alone` approves without him only in a task that
runs without him and withdraws its open asks. Outside the night it needs the personas' read of
that very text. Neither `--read` nor `--alone` counts as his yes.
"""

import os
from dataclasses import replace
from pathlib import Path
from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.asks import inbox
from lem.app.criteria import answer_yes, approve, approve_alone, typed_yes
from lem.app.owner import asked as owner_asked
from lem.cli import owner_word, place
from lem.cli.checks import Given, at_most_one
from lem.records.asks import SOURCES, Source

if TYPE_CHECKING:
    from lem.records.approvals import Approval


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem criteria approve`."""

    slug: str
    path: str | None = None
    small: bool = False
    read: bool = False
    alone: bool = False
    shown: str | None = None
    question: str | None = None
    source: Source | None = None
    typed: str | None = None
    reply: str | None = None


def asked(call: Call) -> approve.Asked:
    """The approval the words ask for."""
    named = Path(call.path) if call.path else None
    if call.small:
        return approve.Asked(by="lem", path=named)
    if call.read:
        return approve.Asked(by="read")
    return approve.Asked(
        by="alone" if call.alone else "owner", path=named, shown=call.shown
    )


def run(call: Call) -> Approval | answer_yes.YesTaken:
    """Approve the task's criteria as the words ask."""
    folder = place.folder()
    if call.alone and call.path is not None:
        bound = inbox.bound(folder, os.environ)
        return approve_alone.approved(folder, call.slug, Path(call.path), bound)
    approving = asked(call)
    if approving.by != "owner":
        return approve.approved(folder, call.slug, approving)
    approving = heard(folder, call, approving)
    bound = inbox.bound(folder, os.environ)
    if call.question is None or call.source is None:
        return typed_yes.approved(folder, call.slug, approving, bound)
    given = (call.question, call.source)
    return answer_yes.taken(folder, call.slug, approving, given, bound)


def heard(folder: Path, call: Call, approving: approve.Asked) -> approve.Asked:
    """His yes, once the proof of his word the call carries holds since the newest ask of the
    criteria reached him (with `--source page` and neither `--typed` nor `--reply`, his answer
    on Lem's page); with no `--shown`, of the bytes that ask showed. A yes to a question
    that no longer waits writes nothing and takes no proof: its receipt is printed again."""
    if owner_asked.receipt_only(folder, call.slug, call.question):
        return approving
    found = owner_asked.criteria_of(
        folder, call.slug, approves=True, on_page=on_page(call)
    )
    page = found.paged(None) if on_page(call) else None
    hear = owner_word.hear(folder, (call.typed, call.reply), found.put, page)
    hear(found.act)
    return replace(approving, shown=approving.shown or found.shown)


def on_page(call: Call) -> bool:
    """Whether the proof of his yes is his answer on Lem's page: `--source page`, with neither
    `--typed` nor `--reply`."""
    proved = call.typed is not None or call.reply is not None
    return call.source == "page" and not proved


def wrong(given: Given) -> str | None:
    """What is wrong with a call that gives `--read` with a file, an approval of the owner's
    or without him with no file, `--shown` with no file of his, or `--question` with no
    `--shown` and `--source`; None when nothing is."""
    named = given["path"] is not None
    reading = bool(given["read"])
    others = reading or given["small"] or given["alone"]
    asked = question_wrong(given, others=bool(others))
    if asked is not None or given["question"] is not None:
        return asked
    if reading and named:
        return "--read freezes the plan's own criteria: no --file"
    if not (named or reading or given["small"]):
        return "approve needs --file: the criteria approved"
    if given["shown"] is not None and (others or not named):
        return (
            "--shown goes with --file, the owner's own approval of what his page showed"
        )
    return None


def question_wrong(given: Given, *, others: bool) -> str | None:
    """What is wrong with a call that answers a question: it is the owner's own yes, with
    the mark of what he was shown and where his answer came from."""
    proved = [flag for flag in owner_word.PROOFS if given.get(flag) is not None]
    if proved and others:
        return "--typed and --reply prove the owner's own yes: no --small, --read or --alone"
    if given["question"] is None:
        return None if given["source"] is None else "--source goes with --question"
    if others:
        return "--question is the owner's own yes: no --small, --read or --alone"
    if given["shown"] is None or given["source"] is None:
        return "--question takes --shown, the mark the ask shows, and --source"
    return None


def fitted(given: Given) -> Given:
    """Refuse a call that names two approvers, or whose words do not fit its approver."""
    at_most_one(given, "small", "read", "alone")
    said = wrong(given)
    if said is not None:
        raise click.UsageError(said, click.get_current_context())
    return given


COMMAND = click.Command(
    "approve",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--file", "path"], help="the criteria approved, with no test lines"
        ),
        click.Option(
            ["--small"],
            is_flag=True,
            help="Lem approves the one criterion of a fast-track task",
        ),
        click.Option(
            ["--read"],
            is_flag=True,
            help="the lead freezes criteria a read found clear",
        ),
        click.Option(
            ["--alone"],
            is_flag=True,
            help="the criteria of a task that runs without the owner, approved without him",
        ),
        click.Option(
            ["--shown"],
            help="with --file: the digest of the file as the owner's page showed it",
        ),
        click.Option(
            ["--question"],
            help="the id of the criteria wait's question the owner answered Yes",
        ),
        click.Option(
            ["--source"],
            type=click.Choice(SOURCES),
            help="with --question: where his answer came from",
        ),
        owner_word.typed_option(),
        owner_word.reply_option(),
    ],
    callback=lambda **given: run(msgspec.convert(fitted(given), Call)),
    help="Approve a task's criteria.",
)
