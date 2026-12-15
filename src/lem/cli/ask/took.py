"""`lem ask took`: the owner's answer to a task's ask, from wherever it came.

    lem ask took SLUG --ask ID --page N --end FILE
    lem ask took SLUG --inbox REPLY_ID [--question ASK/1 --pick LABEL | --no-answer]
    lem ask took SLUG --typed "HIS WORDS" --question ASK/N [--reply REPLY_ID | --from-page]
        [--pick LABEL]

`--page` is refused, whatever FILE says: a page's answer is the owner's only when Lem read the end
of the page it ran in its own process, which `lem ask page SLUG ID` does
(`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, task 3). `--inbox`: after the
owner's reply REPLY_ID, each answer the Inbox holds for the task's asks, by their keys in their
messages, with his own words in each reply no `took` handled, for the session's read; an answer Lem
cannot read, his words with no pick too, comes back in `unread`, and its reply stays unhandled.
`--typed`: his words as the answer to the question ASK/N, typed in the terminal or written in a
reply with no pick (`--reply` names that reply, handled once no other question of the ask holds
words of it that no take read).
Any text of the owner's is a reply like any other, "go alone" or "with me" too.

On a version of the mockup, Lem reads no option from his words by itself: his words with no pick
come back in `unread`, and the session gives its read of them (`model/asks/mockup_words.py`).
`--pick LABEL` is the option his words plainly pick, "Change it" for his notes, recorded with his
words as its note: with `--inbox` and `--question ASK/1`, his words in his replies to the version
that no take handled; with `--typed`, his words, which stay the proof of his word. `--no-answer`,
with `--inbox` and `--question ASK/1`, records nothing for words that answer nothing (a question
back, or "change it" with nothing to change) and keeps his replies as read. Either is refused on
any other question (`mockup-pick`).

`--typed` takes the proof of his word (`cli/owner_word.py`, criterion 9): with `--reply`, his
reply that answers the question in the ask's Inbox thread, and when it picks an option the words
are his answer in it (a label he picked, or his own words there), while a reply of his own words
with no pick leaves the words to the session's reading of them, as `ask-owner` says; with
`--from-page`, his own words on a page of Lem's that Lem could not take as an answer by itself
and kept on the question (`Question.page_words`, `app/owner/word_page.py`; decision 42), the line
`lem ask page` prints for them; with neither, his words are one whole sentence of a message he
typed in this session.
A reply or a sentence is given after the ask reached him (`app/owner/asked.py`).

The first answer of each question is recorded with the withdrawal of the questions it answered in
the Inbox and the stop of each other page of the ask (of a talk's page in the Inbox, once no
question of its ask waits); an effect that fails stays due, and the
command exits 1 with the answers on record. A question answered before records nothing, and its
answer on record is printed with where it came from; for a question a move took to the Inbox, with
the line the session says of the answer that stands (`stands`). His words typed for a question of an
ask the Inbox took read its thread first, and are refused (`inbox-answer-first`) while the Inbox
holds his earlier answer to it, which the session takes first; after his bare "Change it" or his
skip on a version of the mockup, which is no answer, they are read with that pick, and "Change it"
alone again is refused (`mockup-notes`). The criteria's ask records his yes
with no note through `lem criteria approve`, his No with no note through `lem criteria change
--typed`, and prints a note for the session's read.
"""

import os
from types import MappingProxyType
from typing import TYPE_CHECKING

import click
import msgspec
from msgspec.structs import replace

from lem.app.asks import inbox, took_inbox, took_typed
from lem.app.asks.took_out import Read, Took, Typed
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
    pick: str | None = None
    no_answer: bool = False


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
        act = replace(act, pick=typed.pick or typed.words, reads=True)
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
        given = read_of(call)
        return took_inbox.took(folder, call.slug, call.reply_id or "", bound, given)
    typed = typed_of(call, call.typed)
    heard(folder, call, typed)
    return took_typed.took(folder, call.slug, typed, bound)


def typed_of(call: Call, words: str) -> Typed:
    """The owner's words `words` as the answer the words name, with the option the session read
    in them."""
    question = call.question or ""
    return Typed(question=question, words=words, reply=call.reply, pick=call.pick)


def read_of(call: Call) -> Read | None:
    """The session's read of his words in the Inbox on a version of the mockup: the option they
    pick, or no answer; None with neither flag."""
    if call.pick is None and not call.no_answer:
        return None
    return Read(question=call.question or "", pick=call.pick)


def paged_wrong(given: Given) -> bool:
    """Whether `--from-page` comes with no `--typed`, or beside `--reply`."""
    typed, reply = given["typed"], given["reply"]
    return bool(given["from_page"]) and (typed is None or reply is not None)


def read_wrong(given: Given) -> str | None:
    """What is wrong with the session's read the call gives, or None: `--pick` beside
    `--no-answer`, `--no-answer` with no `--inbox`, or either with `--inbox` and no
    `--question`."""
    pick, none = given["pick"], given["no_answer"]
    reply = given["reply_id"]
    if pick is not None and none:
        return "--pick and --no-answer are two reads of his words: give one"
    if none and reply is None:
        return "--no-answer goes with --inbox: his typed words that answer nothing need no take"
    read = pick is not None or none
    if read and reply is not None and given["question"] is None:
        return "--pick and --no-answer with --inbox take --question ASK/1, the version's question"
    return None


def fitted(given: Given) -> Given:
    """Refuse a call that does not give one of its three forms whole."""
    exactly_one(given, "page", "reply_id", "typed")
    if paged_wrong(given):
        raise click.UsageError(
            "--from-page goes with --typed, and names where his words were in place of --reply",
            click.get_current_context(),
        )
    said = read_wrong(given)
    if said is not None:
        raise click.UsageError(said, click.get_current_context())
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
        click.Option(
            ["--pick"],
            metavar="LABEL",
            help=(
                "on a version of the mockup: the option the owner's words plainly pick, "
                '"Change it" for his notes, recorded with his words as its note'
            ),
        ),
        click.Option(
            ["--no-answer"],
            is_flag=True,
            help=(
                "with --inbox, on a version of the mockup: the owner's words answer nothing (a "
                "question back), so Lem records nothing and keeps his replies as read"
            ),
        ),
    ],
    callback=lambda **given: run(msgspec.convert(fitted(given), Call)),
    help=(
        "Take the owner's answer to a task's ask: from the Inbox, or his words, typed or kept "
        "from a page."
    ),
)
