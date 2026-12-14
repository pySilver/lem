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
from msgspec.structs import replace

from lem.app.owner import word

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.app.owner.word_page import Paged
    from lem.ports.plannotator_messages import Put
    from lem.records.base import Moment
    from lem.records.owner_word import OwnerWord

# The words of the two flags, as a command's callback gets them.
PROOFS = ("typed", "reply")
# The proof a call carries: its `--typed` and its `--reply`, each None when not given.
type Proof = tuple[str | None, str | None]
# The check of the proof a call carries, for the act the app names.
type Hear = Callable[[word.Act], OwnerWord]
# The same check, with his own words of what the act should do beside his word.
type HearWords = Callable[[word.Act], word.Heard]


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
    folder: Path, proof: Proof, put: Put | None, page: Paged | None = None
) -> Hear:
    """The check of the proof a call carries (`proof`: its `--typed` and its `--reply`), for
    the act the app names, in the session's own environment; `put` is the question Lem sent
    for the act, which a reply must answer; `page`, his answer on Lem's page of the criteria,
    for a call with `--source page` that gives neither flag."""
    typed, reply = proof
    given = word.Given(typed=typed, reply=reply, put=put, page=page)
    environ = os.environ
    return partial(word.heard, given=given, folder=folder, environ=environ)


def hear_words(folder: Path, proof: Proof, put: Put | None) -> HearWords:
    """The check of the proof a call carries, as `hear` gives it, which gives his own words
    of what the act should do beside his word (`word.heard_words`): his repair at the merge
    call."""
    typed, reply = proof
    given = word.Given(typed=typed, reply=reply, put=put)
    environ = os.environ
    return partial(word.heard_words, given=given, folder=folder, environ=environ)


def since(hear: Hear, moment: Moment) -> Hear:
    """`hear` for an act whose moment is `moment`: for his decision on no breaker that his reply
    proves, the receipt of the ask the reply answers (`app/owner/asked_reply.py`), which the
    app's act of the decision does not know."""
    return lambda act: hear(replace(act, since=moment))
