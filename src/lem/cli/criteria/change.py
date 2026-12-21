"""`lem criteria change`: keep the owner's No and ask again on the standard track before approval.

`--typed` answers the current wait and its asks in one write before the text changes. Check the
question and the text shown so a No to older words cannot change the new ones. Check his
sentence, Inbox reply or page note as for his yes (`cli/owner_word.py`). Keep the message beside
the proof for the next session and the other Inbox notes apart. Only the quote goes into the
withdrawal.

`--file` keeps the old text, writes the correction and asks again under a new question. The same
file finishes an interrupted change. `--pairs` gives each changed criterion before and after.
With `--unchanged` his note changes none and the same text waits again. After approval a change
goes through `lem decisions criterion`.
"""

import os
from pathlib import Path
from typing import TYPE_CHECKING

import click
import msgspec
from msgspec.structs import replace

from lem.app.asks import criteria_read, inbox
from lem.app.criteria import answer_no, change, typed, where
from lem.app.owner import asked as owner_asked
from lem.app.owner import word_reply, word_typed
from lem.app.tasks import again_file
from lem.cli import owner_word, place
from lem.cli.checks import Given, exactly_one
from lem.records.asks import SOURCES, Source
from lem.records.questions import OtherNotes
from lem.store import places

if TYPE_CHECKING:
    from lem.model.criteria.note import Shown
    from lem.ports.plannotator import Plannotator


TYPED = "typed"
PAGE = "page"


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem criteria change`."""

    slug: str
    path: str | None = None
    words: str | None = None
    typed: bool = False
    pairs: bool = False
    unchanged: bool = False
    question: str | None = None
    source: Source | None = None
    shown: str | None = None
    reply: str | None = None


def typed_note(folder: Path, found: owner_asked.Asked, words: str) -> typed.Note:
    """Only identical repeats leave no other message in this typed proof search."""
    proofs, count = word_typed.searched(
        found.act, words, state=places.workspace(folder).state, environ=os.environ
    )
    messages = tuple(proof.message for proof in proofs)
    return typed.Note(
        quote=words,
        messages=messages,
        other_notes=OtherNotes() if count == len(messages) else None,
    )


def heard(folder: Path, call: Call, words: str, bound: Plannotator) -> typed.Note:
    """Refuse his No unless the proof of his word the call carries holds since the newest ask
    of the criteria reached him: his reply that gives the note `words`; else, with `--source
    page`, the note `words` as a sentence of a note he wrote on Lem's page; else the note
    `words` as a sentence he typed."""
    task = where.acting_of(folder, call.slug).read().task
    if call.source == PAGE and call.reply is None:
        found = owner_asked.criteria(task, approves=False, on_page=True)
        page = found.paged(words)
        owner_word.hear(folder, (None, None), found.put, page)(found.act)
        return typed.Note(quote=words)
    found = owner_asked.criteria(task, approves=False)
    if call.reply is not None:
        reply, _, thread = word_reply.read(
            replace(found.act, note=words), call.reply, found.put, bound
        )
        return typed.Note(
            quote=words,
            messages=(reply.message,),
            other_notes=criteria_read.around(
                task,
                owner_asked.newest(task),
                thread,
                call.reply,
                again_file.questions(places.workspace(folder).state, call.slug),
            ),
        )
    return typed_note(folder, found, words)


def run(call: Call) -> Shown | typed.Answered | typed.Again:
    """The change, his typed No, the pairs again, or a new wait of the same criteria."""
    folder, words = place.folder(), call.words or ""
    if call.typed:
        bound = inbox.bound(folder, os.environ)
        note = heard(folder, call, words, bound)
        if call.question and call.source:
            given = (call.question, call.source, call.shown)
            return answer_no.taken(folder, call.slug, note, given, bound)
        return typed.typed(folder, call.slug, note, bound)
    if call.pairs:
        return change.again(folder, call.slug)
    if call.unchanged:
        return typed.unchanged(folder, call.slug)
    return change.changed(folder, call.slug, Path(call.path or ""), words)


def fitted(given: Given) -> Given:
    """Refuse a call that does not give one of its four forms, or whose note does not fit
    it: `--typed` and `--file` take `--words`, the other two take none."""
    exactly_one(given, "path", TYPED, "pairs", "unchanged")
    noted = given["path"] is not None or bool(given[TYPED])
    if noted != (given["words"] is not None):
        said = (
            "--typed and --file take --words"
            if noted
            else "only --typed and --file take --words"
        )
        raise click.UsageError(said, click.get_current_context())
    asked = given["question"] is not None
    paired = asked == (given["source"] is not None)
    if not paired or (asked and not given[TYPED]):
        said = "--question and --source go together, with --typed"
        raise click.UsageError(said, click.get_current_context())
    if given.get("reply") is not None and not given[TYPED]:
        said = "--reply proves the owner's No: it goes with --typed"
        raise click.UsageError(said, click.get_current_context())
    return shown_fits(given)


def shown_fits(given: Given) -> Given:
    """Refuse `--shown` without `--question`: the mark belongs to the No to that question."""
    if given["shown"] is not None and given["question"] is None:
        raise click.UsageError(
            "--shown goes with --question", click.get_current_context()
        )
    return given


COMMAND = click.Command(
    "change",
    params=[
        click.Argument(["slug"]),
        click.Option(["--file", "path"], help="the changed criteria"),
        click.Option(["--words"], help="the owner's note, in his words"),
        click.Option(
            ["--typed"],
            is_flag=True,
            help="record the owner's No typed in the task's session",
        ),
        click.Option(
            ["--pairs"], is_flag=True, help="print the pairs of the newest change again"
        ),
        click.Option(
            ["--unchanged"],
            is_flag=True,
            help="the owner's No changes no criterion: the same criteria wait",
        ),
        click.Option(
            ["--question"],
            help="with --typed: the id of the criteria wait's question the owner answered No",
        ),
        click.Option(
            ["--source"],
            type=click.Choice(SOURCES),
            help="with --question: where his answer came from",
        ),
        click.Option(
            ["--shown"],
            help="with --question: the mark of the criteria the owner's page showed",
        ),
        owner_word.reply_option(),
    ],
    callback=lambda **given: run(msgspec.convert(fitted(given), Call)),
    help="The owner's change of a task's criteria.",
)
