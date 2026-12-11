"""`lem ask took`: the owner's answer to a task's ask, from wherever it came.

    lem ask took SLUG --ask ID --page N --end FILE
    lem ask took SLUG --inbox REPLY_ID
    lem ask took SLUG --typed "HIS WORDS" --question ASK/N [--reply REPLY_ID]

`--page`: the end of the page N the ask ID opened, FILE the page's decision line as Plannotator
printed it, read against that page's own list of questions; his words that name no option keep
their question waiting and come back in `unread`, with the line of `--typed` that takes them, and
any other answer Lem cannot read leaves every question of the page waiting, and the command is
refused with what it could not read. `--inbox`: after the owner's reply REPLY_ID, each answer the
Inbox holds for the task's asks, by their keys in their messages, with his own words in each
reply no `took` handled, for the session's read; an answer Lem cannot read, his words with no
pick too, comes back in `unread`, and its reply stays unhandled. `--typed`: his words as the
answer to the question ASK/N, typed in the terminal or written in a reply with no pick (`--reply`
names that reply, handled once no other question of the ask holds words of it that no take read).
Any text of the owner's is a reply like any other, "go alone" or "with me" too.

The first answer of each question is recorded with the withdrawal of the questions it answered in
the Inbox and the stop of each other page of the ask (of a talk's page in the Inbox, once no
question of its ask waits); an effect that fails stays due, and the
command exits 1 with the answers on record. A question answered before records nothing, and its
answer on record is printed with where it came from; for a question a move took to the Inbox, with
the line the session says of the answer that stands (`stands`). His words typed for a question of an
ask the Inbox took read its thread first, and are refused (`inbox-answer-first`) while the Inbox
holds his earlier answer to it, which the session takes first. The criteria's ask records his yes
with no note through `lem criteria approve`, his No with no note through `lem criteria change
--typed`, and prints a note for the session's read.
"""

import os
from pathlib import Path
from types import MappingProxyType

import click
import msgspec

from lem.app.asks import inbox, took_inbox, took_page, took_typed
from lem.app.asks.took_out import PageEnd, Took, Typed
from lem.cli import place
from lem.cli.checks import Given, exactly_one
from lem.kernel.errors import Refusal
from lem.ports.plannotator_pages import AnnotateEnd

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


def end_of(path: str) -> AnnotateEnd:
    """The page's decision line in the file `path`: its last line of words."""
    lines = [
        line
        for line in Path(path).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    try:
        return msgspec.json.decode(lines[-1] if lines else "", type=AnnotateEnd)
    except msgspec.DecodeError as error:
        raise Refusal(
            "no-decision",
            f"{path} holds no decision line of a page: {error}",
            "--end names the file whose last line is the page's decision, as plannotator "
            "annotate --json printed it",
        ) from error


def run(call: Call) -> Took:
    """Take the owner's answer as the words say."""
    folder = place.folder()
    bound = inbox.bound(folder, os.environ)
    if call.reply_id is not None:
        return took_inbox.took(folder, call.slug, call.reply_id, bound)
    if call.typed is not None:
        return took_typed.took(folder, call.slug, typed_of(call, call.typed), bound)
    return took_page.took(folder, call.slug, ended_of(call), bound)


def ended_of(call: Call) -> PageEnd:
    """The end of the page the words name."""
    end = end_of(call.end or "")
    page = call.page or 0
    return PageEnd(ask=call.ask or "", page=page, end=end)


def typed_of(call: Call, words: str) -> Typed:
    """The owner's words `words` as the answer the words name."""
    question = call.question or ""
    return Typed(question=question, words=words, reply=call.reply)


def fitted(given: Given) -> Given:
    """Refuse a call that does not give one of its three forms whole."""
    exactly_one(given, "page", "reply_id", "typed")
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
        click.Option(["--page"], type=int, help="the number of the page that ended"),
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
    ],
    callback=lambda **given: run(msgspec.convert(fitted(given), Call)),
    help="Take the owner's answer to a task's ask: from a page, the Inbox, or his typed words.",
)
