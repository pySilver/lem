"""The page's proof of the owner's word: his answer on Lem's page of the criteria, which `lem ask
page` read in Lem's own process and kept on that page (`Page.said`)
(`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, task 3: "A page's answer
is proof only when Lem read it in its own process"; criteria 8 and 9, decisions 39 and 40).

The page is the newest page of the newest ask bound to the criteria's wait that ended with his
answer (`app/owner/asked.py`), and it must have ended after that ask reached him. His yes takes
his pick of Yes on it, or his Approve with no pick; his No takes the note of `--words` as one
whole sentence of a note he wrote on it, by the sentence rule of the typed proof
(`model/owner/sentences.py`). The page's own files (`answer.json`) are never read: only what Lem
wrote on the task's record, which no edit tool of a task's session may change (criterion 12.3).

His answer to a question of a talk on Lem's page takes the same proof for his own words, which
Lem could not take as an answer by itself and left for the session (decision 42): the words that
`lem ask page` kept on the question (`Question.page_words`). Their moment is not compared with
the ask's: Lem keeps them only from a page that showed the question, which opens after its ask,
or from one whose questions the move of its ask to the Inbox carried, whose moved ask reached
him later than the page.
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.owner.sentences import folded, sentence_of
from lem.records.ask_steps import Page, PageWords
from lem.records.base import Frozen
from lem.records.owner_word import OwnerWord, shown

if TYPE_CHECKING:
    from lem.app.owner.word import Act
    from lem.records.ask_steps import PageAnswer
    from lem.records.base import Moment

FIX = (
    "give his word another way: one whole sentence of a message the owner typed in this "
    "session after {since} (--typed SENTENCE; for his No, the sentence of --words with "
    "--source typed), or the id of his reply in the Inbox thread of {task} with --reply ID; "
    "with neither, ask the owner and wait for his answer"
)


class Paged(Frozen, frozen=True, kw_only=True):
    """The page's proof a call gives: the newest page of the criteria's ask that ended with
    his answer (None when no page did), and the note of his No that the call quotes (None for
    his yes); for his answer to a question of a talk, his own words that a page of Lem's left
    on it (None when none did)."""

    page: Page | None = None
    quote: str | None = None
    words: PageWords | None = None


def page_word(act: Act, paged: Paged) -> OwnerWord:
    """His word that his answer on Lem's page proves for `act`: his yes when the act carries
    the option Yes, else his No with the note `paged.quote`; for a question of a talk, his own
    words that the page left on it."""
    if act.kind == "question":
        return worded(act, paged.words)
    page = paged.page
    said = page.said if page else None
    at = page.ended_at if page else None
    if said is None or at is None:
        raise refused(
            act, f"no page of Lem's ended with the owner's answer to {act.what}"
        )
    if at <= act.since:
        raise refused(
            act,
            f"his answer on Lem's page came at {shown(at)}, before Lem put {act.what} to him "
            f"at {shown(act.since)}",
        )
    if act.pick is not None:
        return picked(act, said, at)
    return noted(act, (paged.quote or "", said), at)


def picked(act: Act, said: PageAnswer, at: Moment) -> OwnerWord:
    """His yes on the page: his pick of the act's option, or his Approve with no pick."""
    wanted = act.pick or ""
    if not approves(said, wanted):
        what = (
            f"picked {said.pick}"
            if said.pick
            else "picked no option and gave no Approve"
        )
        raise refused(act, f"the owner {what} on Lem's page, which is no {wanted}")
    message = " ".join(said.notes) or wanted
    return OwnerWord(source="page", quote=wanted, message=message, at=at)


def approves(said: PageAnswer, wanted: str) -> bool:
    """Whether his answer on the page is his `wanted` option: his pick of it, or his Approve
    with no pick."""
    if said.pick is None:
        return said.approved
    return folded(said.pick) == folded(wanted)


def noted(act: Act, given: tuple[str, PageAnswer], at: Moment) -> OwnerWord:
    """His No on the page: the quote, one whole sentence of a note he wrote on it."""
    quote, said = given
    for note in reversed(said.notes):
        sentence = sentence_of(note, quote)
        if sentence is not None:
            return OwnerWord(source="page", quote=sentence, message=note, at=at)
    raise refused(
        act,
        f"no note the owner wrote on Lem's page holds the sentence {quote!r} whole "
        f"({len(said.notes)} of his notes searched)",
    )


def worded(act: Act, words: PageWords | None) -> OwnerWord:
    """His answer to a question of a talk: his own words that a page of Lem's left on it."""
    if words is None:
        raise Refusal(
            "owner-word-page",
            f"no page of Lem's left the owner's own words on {act.what}, so the page proves no "
            "word of his for it",
            "give his word another way: with no --from-page, his words in --typed are one "
            f"whole sentence of a message the owner typed in this session after "
            f"{shown(act.since)}; or name his reply in the Inbox thread of {act.task} with "
            "--reply ID; with neither, ask the owner and wait for his answer",
        )
    return OwnerWord(source="page", quote=words.words, message=words.words, at=words.at)


def refused(act: Act, why: str) -> Refusal:
    """The refusal of the page's proof for `act`, with the other two proofs named."""
    return Refusal(
        "owner-word-page",
        f"{why}, so it proves no word of his for {act.what}",
        FIX.format(since=shown(act.since), task=act.task),
    )
