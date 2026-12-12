"""The answer to the question of the ask of a change of the owner's (`change_ask.py`; criterion 9
of `docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`): a bare Yes or No, from
wherever it comes, while the question waits.

Other words would close the question with no pick, and the change would stand as if he had said
Yes (`change_answer.unconfirmed` counts an answered question as his answer). So his words typed in
the session are refused unless they pick Yes or No (`app/asks/took_typed.py`), and on a page
(`model/asks/page_read.py`) and in the Inbox (`app/asks/inbox_read.py`) his words beside his pick
are a fault of words whose line holds `LABEL` and whose text names his pick: the session reads
them and types Yes or No. A fault of form comes first on both paths (two picks of a question that
takes one, an option it does not have): it leaves a page unread whole, and in the Inbox it is a
fault with no line to type. His words under `Other:` are the fault of `unread.py`, whose line
names them, and `checked` refuses that line. Lem's question of what the criterion should say
after his No takes his words, and a question that no longer waits takes any words, which record
nothing.
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.asks import picked, unread

if TYPE_CHECKING:
    from lem.model.asks.answer_lines import Said
    from lem.records.asks import Ask, Question


def choice(question: Question) -> bool:
    """Whether `question` takes a Yes or No and still waits."""
    return question.block != "question-text" and question.state == unread.OPEN


def checked(slug: str, ask: Ask, key: str, words: str, reply: str | None) -> None:
    """Refuse his words `words`, typed for the question `key` (`ASK/N`) of `ask`, the ask of a
    change of his, from the Inbox reply `reply` when they came from one, when they pick neither
    Yes nor No while it waits."""
    number = key.rpartition("/")[2]
    numbered = {str(one.number): one for one in ask.questions}
    found = numbered.get(number)
    if found is None or not choice(found):
        return
    labels = {picked.spaced(option).casefold() for option in found.options}
    if picked.spaced(words).casefold() in labels:
        return
    line = f"--question {key} --reply {reply}" if reply else f"--question {key}"
    raise Refusal(
        "change-answer",
        f"the question {key} asks for the owner's Yes or No on the change of a criterion, "
        f"and {words!r} picks neither",
        f"his Yes: lem ask took {slug} --typed Yes {line}; his No: lem ask took {slug} "
        f"--typed No {line}; ask the owner once when his words say neither",
    )


def worded(
    question: Question, said: Said, reply: str | None = None
) -> unread.Unread | None:
    """His words in `said`, which the Inbox reply `reply` carried, beside his pick on `question`
    while it waits, as a fault of words whose line holds `LABEL` and whose text names his pick,
    so the session tells words that say the same as his pick from words against it; None for a
    bare pick, and for a question in words or one that no longer waits. A caller reads it only
    when `unread.unread_of` finds no fault, so a fault of form never becomes words the session
    may take."""
    words = said.other or said.note or said.text
    if words is None or not choice(question):
        return None
    picks = ", ".join(said.picks)
    beside = f"beside his pick {picks!r}" if picks else "with no pick"
    found = f"his words {words!r} {beside}, where it takes a bare Yes or No"
    return unread.Unread(
        number=question.number,
        why=unread.why_of(question, found),
        typed=unread.LABEL,
        reply=reply,
        words=words,
    )
