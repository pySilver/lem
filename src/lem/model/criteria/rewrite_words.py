"""The words of `lem criteria rewrite`, checked, and the text of the criteria they give (criterion
5 of `docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`): a rewrite has a sentence
before and after on one line each, not the same, and the persona who gave it; its `--was` is the
sentence of the criterion now, or, in a run again of a rewrite on record, the file may say its
`--now` already; and the new text leaves no fence open for the owner's Inbox.
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.criteria import digest, inbox_fences
from lem.model.criteria.read import sheet_of
from lem.model.criteria.rewrite import NAME, rewritten, sentence_of

if TYPE_CHECKING:
    from lem.model.criteria.rewrite import Asked

FORM = (
    'lem criteria rewrite SLUG --number N --was "ITS SENTENCE NOW" --now "THE PERSONA\'S '
    'SENTENCE" --by PERSONA'
)


def checked(asked: Asked) -> Asked:
    """Refuse words that give no rewrite: an empty sentence or persona, a sentence over more
    than one line, or the same sentence twice."""
    empty = not asked.now.strip() or not asked.was.strip()
    faults = (
        (empty, "--was and --now give a sentence"),
        ("\n" in asked.now, "--now is one sentence on one line"),
        (not asked.by.strip(), "--by names the persona who gave the rewrite"),
        (digest.same(asked.was, asked.now), "--now is the same sentence as --was"),
    )
    said = next((why for fault, why in faults if fault), None)
    if said is None:
        return asked
    raise Refusal("rewrite-words", said, FORM)


def new_text(asked: Asked, text: str) -> str:
    """The criteria `text` with the rewrite; refused when `--was` is not the sentence of the
    criterion now, or when the Inbox would read the new text with a fence left open."""
    sentence = sentence_of(sheet_of(text, NAME).criteria, asked.number)
    if not digest.same(sentence, asked.was):
        raise Refusal(
            "rewrite-was",
            f"--was is not the sentence of criterion {asked.number} now: {sentence!r}",
            "give its sentence now as --was; a rewrite that stopped is ended by the same "
            "words as its first run",
        )
    new = rewritten(text, asked)
    inbox_fences.checked(new, NAME)
    return new


def ended_text(asked: Asked, text: str) -> str:
    """The criteria `text` after a run again of the rewrite on record: as they are when they
    say its `--now` already, else with the rewrite."""
    sentence = sentence_of(sheet_of(text, NAME).criteria, asked.number)
    if digest.same(sentence, asked.now):
        return text
    return new_text(asked, text)
