"""Which typed sentence of the owner proves a start again
(`docs/plans/2026-12-14-start-again-with-what-was-learned.md`,
task 3; the task's decision 7).

The check of a typed proof proves only that he typed the sentence after the moment, and reads no
meaning (`app/owner/word_typed.py`). So a start again takes a typed sentence only when, folded as
`model/owner/sentences.py` folds one, it is exactly one of the start again's own ("start again",
"start it again", "start over", "start it over"), or exactly "yes" after the start again's own
ask, and he typed no `?` among the marks at its end. "No.", "Do not start again.", "Start
again?", "Start again?!" and "Yes, start it again from main." prove nothing; nor does "Yes." when
the start again was put to him by a breaker, whose question asks help, start again or drop.
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.owner.sentences import ENDS, folded

if TYPE_CHECKING:
    from lem.records.owner_word import OwnerWord

STARTS = frozenset(("start again", "start it again", "start over", "start it over"))
AGREED = "yes"
ASKED = "?"


def said_start(word: OwnerWord, *, own_ask: bool) -> bool:
    """Whether the owner's typed word `word` says start again: one of its own sentences, or
    "yes" after its own ask (`own_ask`), with no `?` in the run of marks at its end, which
    `folded` strips whole ("Start again?!")."""
    typed = word.quote.rstrip()
    if ASKED in typed[len(typed.rstrip(ENDS)) :]:
        return False
    quote = folded(typed)
    return quote in STARTS or (own_ask and quote == AGREED)


def refusal(word: OwnerWord, slug: str, *, own_ask: bool) -> Refusal | None:
    """Why the owner's typed word `word` proves no start again of `slug`; None for a reply,
    whose pick among the options `app/tasks/again_word.py` read, and for a sentence of the start
    again's own."""
    if word.source != "typed" or said_start(word, own_ask=own_ask):
        return None
    after = ', or "yes" after its own ask' if own_ask else ""
    return Refusal(
        "again-words",
        f"the owner typed {word.quote!r}, which is no sentence of a start again: Lem takes "
        f'"start again", "start it again", "start over" or "start it over"{after}, with no '
        f"question mark, and nothing of {slug} changed",
        "ask the owner in one line for the short sentence, and give it with --typed once he "
        "typed it",
    )
