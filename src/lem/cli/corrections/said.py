"""`lem corrections said`: the owner's words in this repository since a moment, from each channel.

    lem corrections said [--since TIME]

Read only: each thing he wrote since TIME, oldest first, once, with its channel (`typed`,
`notes`, `inbox`, `page`), its moment, his words and where it came from
(`addons/corrections/said.py`). It reads files and programs of this machine and sends nothing
anywhere. A place it could not read is one line of `problems`; a place he does not use gives no
entries. With no `--since`, everything that is kept.
"""

import os
from datetime import datetime

import click
import msgspec

from lem.adapters.claude_said import ClaudeSaid
from lem.adapters.plannotator_inbox import InboxCalls
from lem.adapters.plannotator_notes import PlannotatorNotes
from lem.addons.corrections import said
from lem.cli import place
from lem.kernel.errors import Refusal
from lem.store import places, tasks


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem corrections said`."""

    since: str | None = None


def run(call: Call) -> said.Spoken:
    """The owner's words since `--since`."""
    since = moment_of(call.since)
    where = places.workspace(place.folder())
    checkout, environ = where.checkout, os.environ
    readers = said.Readers(
        sessions=ClaudeSaid(checkout=checkout, environ=environ),
        notes=PlannotatorNotes(checkout=checkout, environ=environ),
        threads=InboxCalls(checkout=checkout, environ=environ),
        records=lambda: tasks.every(where.state),
    )
    return said.spoken(readers, since)


def moment_of(given: str | None) -> datetime | None:
    """The moment `--since` names, with its zone; refused for a text that is none."""
    if given is None:
        return None
    try:
        moment = datetime.fromisoformat(given)
    except ValueError:
        moment = None
    if moment is None or moment.tzinfo is None:
        raise Refusal(
            "since",
            f"--since is a moment with its zone, as 2026-12-07T00:00:00Z, not {given!r}",
            "give the moment in that form",
        )
    return moment


COMMAND = click.Command(
    "said",
    params=[
        click.Option(
            ["--since"],
            help="the moment to read from, as 2026-12-07T00:00:00Z (default: everything)",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="The owner's words in this repository since a moment, from each channel.",
)
