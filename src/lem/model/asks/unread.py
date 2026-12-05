"""An answer of the owner that Lem cannot read for its question, with what the session does with
it (criterion 9 of `docs/plans/2026-12-04-questions-on-plannotator.md`; criterion 2 of
`docs/plans/2026-12-04-ask-answers-never-lost.md`; criteria 1 and 3 of
`docs/plans/2026-12-04-answered-reply-clears.md`).

His own words for a choice question, under `Other:` or in the answer's box with no pick, are a
fault of words: Lem takes no pick from them by itself, and the session reads them and takes them
with `lem ask took --typed`. The fault names the line of that command, with the task, the
question as `ASK/N` and the Inbox reply that carried them, so the session needs nothing more to
take them; two questions of one prompt are then two keys. The line names his words under
`Other:`, escaped for the shell, and `LABEL` for his words with no pick on a question that waits,
where the session types the option they name. The fault of a question that no longer waits says
so: answered before, with the answer on record and where it came from, or withdrawn, with no
answer; its line names his words also when he picked none, since no option of them is taken, and
the session runs it as it is. Any other fault (a line of no answer's form, an option the question
does not have, two picks of a question that takes one, a pick on a question in words) is the
session's to say.
"""

from typing import TYPE_CHECKING

from lem.model.asks import answer_owes, late, picked
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.model.asks.answer_lines import Said
    from lem.records.asks import Question

# The line of `lem ask took` that takes his words, when the fault does not know the task.
TYPED = "lem ask took --typed"
# What the session types for his words with no pick on a question that waits: the option his
# words name.
LABEL = "LABEL"
# The characters a shell reads inside double quotes, which a backslash escapes.
SHELL = ("\\", '"', "$", "`")
OPEN = "open"


class Unread(Frozen, frozen=True, kw_only=True):
    """An answer Lem could not read for one question: the question's number in the ask, why,
    what the session types for it when it is a fault of his words (his own words, or `LABEL`;
    None for any other fault), and the Inbox reply that carried it."""

    number: int
    why: str
    typed: str | None = None
    reply: str | None = None

    def taken(self, question: Question) -> bool:
        """Whether a take read the reply that carried this answer for `question`: the session
        took his words in it, or a take read it as a late answer, so a later read of the
        thread does not give them again."""
        return late.read_before(question, self.reply)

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
            typed = quoted(self.typed)
            line = f'lem ask took {slug} --typed "{typed}" {question}{reply}'
        return f"{self.why}; the session reads them and takes them with {line}"


def quoted(words: str) -> str:
    """`words` as they stand inside double quotes of a shell line: each backslash, double
    quote, dollar and backquote escaped."""
    for one in SHELL:
        words = words.replace(one, f"\\{one}")
    return words


def state_of(question: Question) -> str:
    """What the fault says of a question that no longer waits: answered before, with the
    answer on record and where it came from, or withdrawn, with no answer."""
    answer = question.answer
    if answer is None:
        return "withdrawn, no longer asked, with no answer"
    place = answer_owes.PLACES.get(answer.source, answer.source)
    return f"answered before with {answer.words!r} from {place}"


def why_of(question: Question, found: str) -> str:
    """Why the fault `found` is one, with the state of a question that no longer waits."""
    if question.state == OPEN:
        return f"the question {question.prompt!r}: {found}"
    return f"the question {question.prompt!r}, {state_of(question)}: {found}"


def typed_of(question: Question, said: Said) -> str | None:
    """What the session types for his words with no pick: the option they name on a question
    that waits; his words themselves on one that no longer waits, where no option is taken."""
    if not picked.unpicked(question, said):
        return None
    return LABEL if question.state == OPEN else said.text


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
        typed = typed_of(question, said)
    else:
        found = f"his own words, which name no option: {said.other!r}"
        typed = said.other
    if found is None:
        return None
    return Unread(
        number=question.number,
        why=why_of(question, found),
        typed=typed,
        reply=reply,
    )


def fault_of(question: Question, said: Said) -> str | None:
    """Why `said` is no answer Lem can read for `question`, or None when it reads."""
    found = unread_of(question, said)
    return found.told() if found else None
