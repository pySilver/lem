"""What the session says of a second answer to a moved question
(`docs/plans/2026-12-10-away-from-the-mac-moves-the-talk.md`, task 4, criterion 5).

Lem takes the first answer the owner gives to a question a move took to his Inbox, there or typed
in the session; a later one records nothing (`model/asks/answering.py`). For each such question,
`lem ask took` gives one line the session says to him: which answer stands, where and when he gave
it, at the Mac's own hour, and that he changes it by saying so in the session, since no command
reopens an answer.
"""

from typing import TYPE_CHECKING

from lem.model.asks import answer_owes

if TYPE_CHECKING:
    from lem.model.asks.answering import Taken
    from lem.records.task import Task

# The line of criterion 5.
STANDS = (
    "Your answer from {place} at {hour} stands: {prompt} {words}. To change it, say so in this "
    "session."
)


def line_of(taken: Taken) -> str | None:
    """The line of the answer on record of `taken`, or None when it has none (a question
    withdrawn with no answer)."""
    answer = taken.answer
    if answer is None:
        return None
    moment = answer.sent_at or answer.at
    return STANDS.format(
        place=answer_owes.PLACES.get(answer.source, answer.source),
        hour=moment.astimezone().strftime("%H:%M"),
        prompt=taken.prompt,
        words=answer.words,
    )


def stands(task: Task, before: tuple[Taken, ...]) -> tuple[str, ...]:
    """The line of each answer on record that a later answer met, for a question of a moved
    ask of `task`."""
    moved = frozenset(ask.id for ask in task.asks if ask.moved_from)
    lines = (line_of(one) for one in before if ask_of(one) in moved)
    return tuple(line for line in lines if line is not None)


def ask_of(taken: Taken) -> str:
    """The id of the ask of the question `taken`, named `ASK/N`."""
    return taken.question.rpartition("/")[0]
