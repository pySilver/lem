"""`lem ask took`: take the owner's first answer to each question of an ask.

Only `lem ask page` can read the end of the page it ran, so refuse `--page`. Leave an unread
Inbox reply for the session. For `--typed`, check his words against his reply, the note Lem kept
on the page or a whole sentence he typed after the ask (`cli/owner_word.py`). A mockup takes
only his pick on its card. Take an earlier Inbox answer before one he typed.

Record the answer with the withdrawals and page stops it calls for. A failed step stays due and
the answer stands on another call. For the criteria, pass a bare Yes or No to `lem criteria
approve` or `lem criteria change` and give a note to the session to read.
"""

import os
from types import MappingProxyType
from typing import TYPE_CHECKING

import click
import msgspec
from msgspec.structs import replace

from lem.app.asks import inbox, took_inbox, took_typed
from lem.app.asks.took_out import Took, Typed
from lem.app.owner import asked as owner_asked
from lem.app.owner.word_page import Paged
from lem.cli import owner_word, place
from lem.cli.checks import Given, exactly_one
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from pathlib import Path

# The words each form takes with it.
WANTS = MappingProxyType({"page": ("ask", "end"), "typed": ("question",)})


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem ask took`."""

    slug: str
    ask: str | None = None
    page: int | None = None
    end: str | None = None
    reply_id: str | None = None
    typed: str | None = None
    question: str | None = None
    reply: str | None = None
    from_page: bool = False


def page_refused(call: Call) -> Refusal:
    """The refusal of a page's end that a file names: only Lem's own read of the page it ran
    takes the owner's answer from it."""
    ask = call.ask or "ASK"
    return Refusal(
        "page-end-file",
        f"the end of page {call.page} of the ask {ask} comes from a file the caller names "
        f"({call.end}), and a file proves no answer of the owner's: nothing was recorded",
        f"lem ask page {call.slug} {ask} opens the page and takes his answer from its end "
        "itself",
    )


def heard(folder: Path, call: Call, typed: Typed) -> None:
    """Refuse his words unless the proof of his word the call carries holds: his reply with
    `--reply`, which must give those words as his answer when it picks an option, his words that
    a page of Lem's kept on the question with `--from-page`, else his words as a sentence he
    typed."""
    found = owner_asked.question_of(folder, call.slug, typed)
    act = found.act
    proof: owner_word.Proof = (typed.words, None)
    page = None
    if typed.reply is not None:
        proof = (None, typed.reply)
        act = replace(act, pick=typed.words, reads=True)
    elif call.from_page:
        proof = (None, None)
        page = Paged(words=found.words)
    owner_word.hear(folder, proof, found.put, page)(act)


def run(call: Call) -> Took:
    """Take the owner's answer as the words say."""
    if call.reply_id is None and call.typed is None:
        raise page_refused(call)
    folder = place.folder()
    bound = inbox.bound(folder, os.environ)
    if call.typed is None:
        return took_inbox.took(folder, call.slug, call.reply_id or "", bound)
    typed = typed_of(call, call.typed)
    heard(folder, call, typed)
    return took_typed.took(folder, call.slug, typed, bound)


def typed_of(call: Call, words: str) -> Typed:
    """The owner's words `words` as the answer the words name."""
    question = call.question or ""
    return Typed(question=question, words=words, reply=call.reply)


def paged_wrong(given: Given) -> bool:
    """Whether `--from-page` comes with no `--typed`, or beside `--reply`."""
    typed, reply = given["typed"], given["reply"]
    return bool(given["from_page"]) and (typed is None or reply is not None)


def fitted(given: Given) -> Given:
    """Refuse a call that does not give one of its three forms whole."""
    exactly_one(given, "page", "reply_id", "typed")
    if paged_wrong(given):
        raise click.UsageError(
            "--from-page goes with --typed, and names where his words were in place of --reply",
            click.get_current_context(),
        )
    for form, needs in WANTS.items():
        lacking = [f"--{need}" for need in needs if given[need] is None]
        if given[form] is not None and lacking:
            listed = " and ".join(lacking)
            raise click.UsageError(
                f"--{form} takes {listed}", click.get_current_context()
            )
    return given


COMMAND = click.Command(
    "took",
    params=[
        click.Argument(["slug"]),
        click.Option(["--ask"], help="with --page: the ask whose page ended"),
        click.Option(
            ["--page"],
            type=int,
            help="refused: lem ask page takes the owner's answer from a page's end",
        ),
        click.Option(
            ["--end"], help="with --page: the file of the page's decision line"
        ),
        click.Option(
            ["--inbox", "reply_id"], help="the id of the owner's reply in the Inbox"
        ),
        click.Option(
            ["--typed"], help="the owner's words, as the answer to --question"
        ),
        click.Option(["--question"], help="with --typed: the question, as ASK/N"),
        click.Option(
            ["--reply"], help="with --typed: the Inbox reply the owner's words are in"
        ),
        click.Option(
            ["--from-page"],
            is_flag=True,
            help="with --typed: the owner's words are on a page of Lem's, which kept them",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(fitted(given), Call)),
    help=(
        "Take the owner's answer to a task's ask: from the Inbox, or his words, typed or kept "
        "from a page."
    ),
)
