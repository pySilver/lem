"""The two flags that carry the proof of the owner's word on a command in his name, and the check
of that proof that the command gives the app
(`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, tasks 2 and 3; decision 33):
`--typed SENTENCE`, one whole sentence of a message he typed in the session that runs the
command, and `--reply ID`, his reply in the task's Inbox thread. The app reads the act's moment
under its lock and asks the check (`app/owner/word.py`, `heard`) with it; with `--reply`, the
question Lem sent for the act comes from the board's record of the Inbox, which the command
reads, since the app imports no add-on.
"""

import os
from functools import partial
from typing import TYPE_CHECKING

import click

from lem.app.owner import word

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.ports.plannotator_messages import Put
    from lem.records.owner_word import OwnerWord

# The proof a call carries: its `--typed` and its `--reply`, each None when not given.
type Proof = tuple[str | None, str | None]


def typed_option() -> click.Option:
    """`--typed SENTENCE`."""
    return click.Option(
        ["--typed"],
        metavar="SENTENCE",
        help=(
            "the proof of the owner's word: one whole sentence of a message he typed in this "
            "session"
        ),
    )


def reply_option() -> click.Option:
    """`--reply ID`."""
    return click.Option(
        ["--reply"],
        metavar="ID",
        help=(
            "the proof of the owner's word: the id of his reply to Lem's question in the "
            "task's Inbox thread"
        ),
    )


def hear(
    folder: Path, proof: Proof, put: Put | None
) -> Callable[[word.Act], OwnerWord]:
    """The check of the proof a call carries (`proof`: its `--typed` and its `--reply`), for
    the act the app names, in the session's own environment; `put` is the question Lem sent
    for the act, which a reply must answer."""
    typed, reply = proof
    given = word.Given(typed=typed, reply=reply, put=put)
    environ = os.environ
    return partial(word.heard, given=given, folder=folder, environ=environ)
