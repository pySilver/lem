"""A restart must not send the first settings twice. The alternatives on the
block determine the guesses. Check the Inbox only for a repeat, because a skip
or a note can leave a question open on the task without proving a choice.
"""

from typing import TYPE_CHECKING

from lem.app.owner import asked_reply, word_reply
from lem.kernel.errors import Refusal
from lem.model.decisions import first_settings
from lem.model.owner.sentences import folded

if TYPE_CHECKING:
    from lem.ports.plannotator_messages import Replies
    from lem.ports.plannotator_threads import ThreadMessage, ThreadQuestion
    from lem.records.asks import Ask, Question
    from lem.records.task import Task


def labels(question: Question) -> frozenset[str]:
    """The Keep label and the one change on offer per setting."""
    return frozenset(map(folded, question.options))


def settings(ask: Ask) -> Question | None:
    """A complete first-settings block. Separate follow-up questions always pass."""
    for question in ask.questions:
        if first_settings.group(question) and first_settings.complete(
            question, labels(question)
        ):
            return question
    return None


def proves(
    block: ThreadQuestion,
    message: ThreadMessage,
    reply: ThreadMessage | None,
    question: Question,
) -> bool:
    """A pick from the owner that can still prove a setting on this block."""
    answer = block.answer
    if block.state != "sent" or not word_reply.taken(answer):
        return False
    if (
        reply is None
        or reply.author.kind != "person"
        or reply.created_at <= message.created_at
    ):
        return False
    return (
        bool(answer.selected)
        and not asked_reply.has_words(answer)
        and labels(question).issuperset(map(folded, answer.selected))
    )


def recovery(ask: Ask, question: Question, inbox: Replies) -> str | None:
    """An unsent ask already has a retry key. A live one may have an unsent pick."""
    receipt = ask.receipt
    if receipt is None:
        return "Retry its send" if question.state == "open" else None
    messages = {one.id: one for one in inbox.thread(receipt.thread_id).messages}
    message = messages.get(receipt.message_id)
    blocks = {one.key: one for one in message.questions} if message else {}
    block = blocks.get(question.key or "")
    if message is None or block is None:
        return None
    if block.state in {"open", "picked"}:
        return "Use the open question" if question.state == "open" else None
    if proves(block, message, messages.get(block.sent_reply_id or ""), question):
        return f"Use the reply {block.sent_reply_id}"
    return None


def checked(task: Task, ask: Ask, inbox: Replies) -> None:
    """Compare only with the latest group. A change of guesses starts a new one."""
    group = settings(ask)
    if group is None:
        return
    for earlier in reversed(task.asks):
        previous = settings(earlier)
        if previous is None:
            continue
        if labels(group) != labels(previous):
            return
        fix = recovery(earlier, previous, inbox)
        if fix:
            raise Refusal(
                "settings-asked",
                f"the ask {earlier.id} of {task.slug} already holds these settings",
                f"{fix}. Run lem ask show {task.slug} and lem decisions list {task.slug}. "
                "Ask only what still needs an answer",
            )
        return
