"""His typed words wait for his earlier answer in the Inbox
(`docs/plans/2026-12-10-away-from-the-mac-moves-the-talk.md`, task 4, criterion 5, and decision 13
of the task: the gate's pick).

The first answer the owner gives to a question is the one Lem takes, in the Inbox or typed in the
session. An answer he sent from his phone reaches the session only when it reads his reply, so a
take of his typed words alone could come before an earlier answer that no session read yet. So
his words typed for a question of an ask the Inbox took (a receipt on record) read that ask's
thread once before anything is recorded, and are refused (`inbox-answer-first`) while the Inbox
holds his sent answer to that question: the fix takes that answer first, and his typed words are
then a second answer, which records nothing and says which one stands (`moved_said.py`). The
criteria's typed yes or No reads the thread of each criteria's ask of the wait the Inbox took the
same way, a moved ask that carries the criteria's question too (`model/asks/moved_criteria.py`).

A line or the criteria of a talk that no move took have no receipt, so his typed words there read
no thread and need no Inbox that runs; a talk's page has its receipt (`Ask.at_mac`), so his words
for it read its thread first, as for any ask the Inbox took.
"""

from typing import TYPE_CHECKING

from lem.app.asks import inbox_read
from lem.kernel.errors import Refusal
from lem.model.asks import criteria_asks, made, moved_criteria

if TYPE_CHECKING:
    from lem.ports.plannotator import Plannotator
    from lem.ports.plannotator_threads import Thread, ThreadQuestion
    from lem.records.asks import Ask, Question
    from lem.records.task import Task

OPEN = "open"


def sent_in(thread: Thread, ask: Ask, question: Question) -> ThreadQuestion | None:
    """The Inbox's record of `question` of `ask` in the ask's message as `thread` holds it,
    when the owner sent an answer to it; None when he sent none, or the thread no longer holds
    the message."""
    if ask.receipt is None:
        return None
    shown = {one.id: one for one in thread.messages}
    message = shown.get(ask.receipt.message_id)
    return None if message is None else inbox_read.sent(message, question)


def refusal(slug: str, key: str, found: ThreadQuestion) -> Refusal:
    """The refusal of his typed words for the question `key` while the Inbox holds his sent
    answer `found` to it, with the line that takes that answer first."""
    reply = found.sent_reply_id
    take = f"lem ask took {slug} --inbox {reply}" if reply else f"lem ask show {slug}"
    return Refusal(
        "inbox-answer-first",
        f"the owner answered the question {key} of {slug} in his Inbox before he typed these "
        "words, and Lem takes his first answer",
        f"take his Inbox answer first: lem ask show {slug} lists his reply, and {take} takes "
        "it; then take his typed words again, which Lem gives as a second answer that it does "
        "not take",
    )


def checked(task: Task, ask: Ask, question: Question, plannotator: Plannotator) -> None:
    """Refuse his typed words for `question` of `ask` while the Inbox holds his sent answer to
    it; a question that no longer waits, or an ask the Inbox never took, reads no thread."""
    if ask.receipt is None or question.state != OPEN:
        return
    found = sent_in(plannotator.thread(ask.receipt.thread_id), ask, question)
    if found is not None:
        raise refusal(task.slug, f"{ask.id}/{question.number}", found)


def criteria_bound(task: Task, question: str | None) -> tuple[Ask, ...]:
    """Each criteria's ask the Inbox took that waits on the criteria's wait `question` (the
    wait that stands when None), a moved ask that carries the criteria's question too."""
    asked = question or criteria_asks.standing(task)
    return tuple(
        ask
        for ask in task.asks
        if ask.criteria is not None
        and ask.criteria.question == asked
        and ask.receipt is not None
        and made.waiting(ask)
    )


def criteria_open(task: Task, ask: Ask) -> tuple[Question, ...]:
    """The questions of `ask` that the criteria's wait answers and that still wait."""
    numbers = moved_criteria.criteria_numbers(task, ask)
    return tuple(
        one for one in ask.questions if one.number in numbers and one.state == OPEN
    )


def thread_of(read: dict[str, Thread], ask: Ask, plannotator: Plannotator) -> Thread:
    """The thread of the message of `ask`, read once for all the asks of one command."""
    thread_id = ask.receipt.thread_id if ask.receipt else ""
    if thread_id not in read:
        read[thread_id] = plannotator.thread(thread_id)
    return read[thread_id]


def criteria_checked(
    task: Task, question: str | None, plannotator: Plannotator
) -> None:
    """Refuse his typed yes or No to the criteria's wait `question` (the wait that stands when
    None) while the Inbox holds his sent answer to its question in an ask it took; each
    thread is read once."""
    read: dict[str, Thread] = {}
    for ask in criteria_bound(task, question):
        thread = thread_of(read, ask, plannotator)
        for one in criteria_open(task, ask):
            found = sent_in(thread, ask, one)
            if found is not None:
                raise refusal(task.slug, f"{ask.id}/{one.number}", found)
