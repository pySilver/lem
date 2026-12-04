"""An answer of the owner that Lem cannot read for its question, with what the session does with
it (criterion 9 of `docs/plans/2026-12-04-questions-on-plannotator.md`; criterion 2 of
`docs/plans/2026-12-04-ask-answers-never-lost.md`).

His own words for a choice question, under `Other:` or in the answer's box with no pick, are a
fault of words: Lem takes no pick from them by itself, and the session reads them and takes them
with `lem ask took --typed`. The fault names the line of that command, with the task, the
question as `ASK/N` and the Inbox reply that carried them, so the session needs nothing more to
take them; two questions of one prompt are then two keys. Any other fault (a line of no answer's
form, an option the question does not have, two picks of a question that takes one, a pick on a
question in words) is the session's to say.
"""

from typing import TYPE_CHECKING

from lem.model.asks import picked
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.model.asks.answer_lines import Said
    from lem.records.asks import Question

# The line of `lem ask took` that takes his words, when the fault does not know the task.
TYPED = "lem ask took --typed"
# What the session types for his words: his own words under `Other:`, or the option his words
# name when he picked none.
WORDS = "WORDS"
LABEL = "LABEL"


class Unread(Frozen, frozen=True, kw_only=True):
    """An answer Lem could not read for one question: the question's number in the ask, why,
    what the session types for it when it is a fault of his words (`WORDS` or `LABEL`; None for
    any other fault), and the Inbox reply that carried it."""

    number: int
    why: str
    typed: str | None = None
    reply: str | None = None

    def taken(self, question: Question) -> bool:
        """Whether the answer on record of `question` came from the reply that carried this
        answer: the session took his words in it, so a later read of the thread does not give
        them again."""
        answer = question.answer
        return (
            answer is not None and self.reply is not None and answer.reply == self.reply
        )

    def told(self, slug: str | None = None, ask: str | None = None) -> str:
        """The fault as the session reads it; for his words, with the line of `lem ask took`
        that takes them, which names the task, the question `ASK/N` and the reply when `slug`
        and `ask` are given."""
        if self.typed is None:
            return self.why
        line = TYPED
        if slug is not None and ask is not None:
            reply = f" --reply {self.reply}" if self.reply else ""
            question = f"--question {ask}/{self.number}"
            line = f'lem ask took {slug} --typed "{self.typed}" {question}{reply}'
        return f"{self.why}; the session reads them and takes them with {line}"


def unread_of(
    question: Question, said: Said, reply: str | None = None
) -> Unread | None:
    """What of `said` Lem cannot read as an answer to `question`, which the Inbox reply `reply`
    carried; None when it reads."""
    typed: str | None = None
    if said.faults:
        found = "; ".join(said.faults)
    elif said.other is None:
        found = picked.words_fault(question, said)
        typed = LABEL if picked.unpicked(question, said) else None
    else:
        found = f"his own words, which name no option: {said.other!r}"
        typed = WORDS
    if found is None:
        return None
    return Unread(
        number=question.number,
        why=f"the question {question.prompt!r}: {found}",
        typed=typed,
        reply=reply,
    )


def fault_of(question: Question, said: Said) -> str | None:
    """Why `said` is no answer Lem can read for `question`, or None when it reads."""
    found = unread_of(question, said)
    return found.told() if found else None
