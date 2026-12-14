"""The strict read of a page of questions: the part "Answers to your questions" of the owner's
feedback, read against that page's own list of keys (criterion 9 of
`docs/plans/2026-12-04-questions-on-plannotator.md`, "One answer, wherever it comes from").

Plannotator numbers the questions of the page it shows (`formatQuestionAnswersSection` of
`packages/core/question-block.ts`, at the tag `v0.29.18`): `### Q1. PROMPT (line L)` is the first
key of that page, whatever the ask's number of that question, so a page opened again with only
the open questions reads by its own list. Each answer names a question of the page by its number
and its prompt as the page showed it (`shown_prompts.py`), and an option the question has. A page
records what it could read (`docs/plans/2026-12-04-ask-answers-never-lost.md`, decision 6): his
words that name no option, with no pick or under `Other:`, are a fault of words, and that question
alone stays open for the session to read his words, while the page's other answers are taken. Any
other fault (no part of answers, a heading or a prompt that does not match, a question not on the
page, an option the question does not have) leaves the whole page unread: every question still
waits, and the faults say what Lem could not read. A skip, a note with no pick, and the list
"Unanswered" answer nothing; the page of a version of the mockup is read again by its own rule
(`mockup_end.py`, `on_page`). On the ask of a change of his, which takes a bare Yes or No
(`bare_answer.py`), his words beside his pick, or a note with no pick, are a fault of words too,
read only when the answer has no other fault. His words that ask for an explainer of the page,
with no pick or under `Other:`, are read before all of that: no answer and no fault, and that
question stays open as one that asks for an explainer (`explain_asked.py`); the take that writes
the question gives it while it waits (`explain_asked.given_on`). On the ask of a change of his
they are words like any other: that ask is never closed and put again, since only `lem decisions
criterion` writes it.
"""

import re
from functools import reduce
from typing import TYPE_CHECKING

from lem.model.asks import (
    answer_lines,
    bare_answer,
    explain_asked,
    feedback,
    picked,
    unread,
)
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.records.asks import Ask, Question

HEADED = re.compile(r"### Q(?P<number>\d+)\. (?P<prompt>.+?)(?: \(line \d+\))?")
UNANSWERED = "### Unanswered"
GONE = re.compile(r"### .+ \(this question is no longer in the document\)")
# The lines of the unanswered list, which answer nothing.
LISTED = re.compile(r"- Q\d+\. .*")
NO_PART = 'the page\'s output has no part "Answers to your questions"'

type Lines = tuple[str, ...]
type Headed = tuple[str, Lines]


class PageRead(Frozen, frozen=True, kw_only=True):
    """What a page's feedback answers: each answer Lem read, his notes for the session's read,
    each fault, the faults of his words among them, which keep only their question open, and
    each request of his for an explainer, which keeps its question open too."""

    picks: tuple[picked.Pick, ...] = ()
    notes: tuple[str, ...] = ()
    faults: tuple[str, ...] = ()
    worded: tuple[unread.Unread, ...] = ()
    explain: tuple[explain_asked.Request, ...] = ()

    def plus(self, other: PageRead) -> PageRead:
        """This read, then `other`."""
        return PageRead(
            picks=(*self.picks, *other.picks),
            notes=(*self.notes, *other.notes),
            faults=(*self.faults, *other.faults),
            worded=(*self.worded, *other.worded),
            explain=(*self.explain, *other.explain),
        )

    def unread_whole(self) -> bool:
        """Whether a fault that is not of his words leaves the whole page unread."""
        return len(self.faults) > len(self.worded)


def headed(lines: Lines) -> list[Headed]:
    """The answers' part cut at each `### ` heading, each with the lines under it; the lines
    above the first heading come first, under no heading."""
    found: list[Headed] = [("", ())]
    for line in lines:
        if line.startswith("### "):
            found.append((line.rstrip(), ()))
        else:
            heading, under = found.pop()
            found.append((heading, (*under, line)))
    return found


def question_at(ask: Ask, keys: Lines, named: re.Match[str]) -> Question | str:
    """The question the page shows as `Q{number}` by its list of keys, with the prompt the
    heading names; else the fault."""
    number = int(named["number"])
    prompt = named["prompt"]
    by_key = {str(one.number): one for one in ask.questions}
    shown = dict(enumerate(keys, start=1))
    question = by_key.get(shown.get(number, ""))
    if question is None:
        return f"Q{number} is no question of this page"
    if picked.spaced(prompt) != picked.spaced(question.prompt):
        return f"Q{number} answers {prompt!r}, not {question.prompt!r}"
    return question


def heading_fault(heading: str, lines: Lines) -> PageRead:
    """What a heading that names no question of the page says: the count above the first
    answer and the unanswered list answer nothing; any other line of theirs, or any other
    heading, is a fault."""
    allowed = {"": feedback.COUNT, UNANSWERED: LISTED}.get(heading)
    if allowed is None:
        gone = GONE.fullmatch(heading) is not None
        said = (
            "an answer to a question the page no longer shows" if gone else "a heading"
        )
        return PageRead(faults=(f"{said}: {heading!r}",))
    words = (line.strip() for line in lines)
    unknown = [one for one in words if one and not allowed.fullmatch(one)]
    return PageRead(faults=tuple(f"a line of no answer: {one!r}" for one in unknown))


def answer_to(question: Question, lines: Lines, *, bare: bool = False) -> PageRead:
    """What the lines under `question`'s heading answer; with `bare`, a question of the ask of
    a change of his, which takes a bare Yes or No."""
    said = answer_lines.said_of(lines)
    request = None if bare else explain_asked.requested(question, said)
    if request is not None:
        return PageRead(explain=(request,))
    fault = unread.unread_of(question, said)
    if fault is None and bare:
        fault = bare_answer.worded(question, said)
    if fault is not None:
        worded = () if fault.typed is None else (fault,)
        return PageRead(faults=(fault.told(),), worded=worded)
    pick = picked.pick_of(question, said)
    if pick is not None:
        return PageRead(picks=(pick,))
    if said.note is None:
        return PageRead()
    return PageRead(notes=(f"{question.prompt}: {said.note}",))


def one_answer(ask: Ask, keys: Lines, block: Headed) -> PageRead:
    """What one heading of the answers' part and its lines say."""
    heading, lines = block
    named = HEADED.fullmatch(heading)
    if named is None:
        return heading_fault(heading, lines)
    question = question_at(ask, keys, named)
    if isinstance(question, str):
        return PageRead(faults=(question,))
    return answer_to(question, lines, bare=ask.change is not None)


def read_page(text: str, keys: Lines, ask: Ask) -> PageRead:
    """What the feedback `text` of a page that shows the questions `keys` of `ask` answers."""
    parts = feedback.parts_of(text)
    rest = PageRead(notes=(parts.rest,) if parts.rest else ())
    if parts.answers is None:
        return rest.plus(PageRead(faults=(NO_PART,)))
    read = (one_answer(ask, keys, block) for block in headed(parts.answers))
    return reduce(PageRead.plus, read, PageRead()).plus(rest)
