"""Bind a decision to one answer on one ask of the task.

Use one read of the Inbox for the receipt, the author's reply and the choice. A reply
can answer several asks. Only one may prove the decision. For the first settings, only
the picks on their own block count. Other decisions can cite a sentence of a note too.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.owner import word_reply
from lem.kernel.errors import Refusal
from lem.model.decisions import first_settings
from lem.model.owner.sentences import folded
from lem.ports.plannotator_messages import Put

if TYPE_CHECKING:
    from lem.app.owner.word import Act
    from lem.ports.plannotator_messages import Replies
    from lem.ports.plannotator_threads import ThreadAnswer, ThreadMessage
    from lem.records.asks import Ask, Question, Receipt
    from lem.records.owner_word import OwnerWord
    from lem.records.task import Task

type Messages = dict[str, ThreadMessage]
type Sent = tuple[Ask, Receipt]


def refused(task: Task, reply: str, why: str) -> Refusal:
    """The refusal of a reply that answers no unique ask of `task`."""
    return Refusal(
        "owner-word-reply",
        f"{why}, so the owner's reply {reply} proves no decision of his on {task.slug}",
        f"give the id of the owner's reply to an ask of {task.slug} in its Inbox thread with "
        "--reply, or one whole sentence of a message he typed in this session with --typed; "
        "with neither, ask the owner and wait for his answer",
    )


def has_words(answer: ThreadAnswer) -> bool:
    """Words beside the picks can change a choice."""
    words = (answer.other, answer.note, answer.text)
    return any(part and part.strip() for part in words)


def setting(
    question: Question, put: Put, message: ThreadMessage, decision: Choice
) -> tuple[Put, str] | None:
    """Only labels without other words on the settings block prove a choice. A note
    can contradict a pick or a guess the owner kept."""
    if not question.key:
        return None
    block = replace(put, key=question.key)
    sent = word_reply.answers(block, message, decision.reply)
    if len(sent) != 1:
        return None
    answer = sent[0]
    if has_words(answer):
        raise Refusal(
            "owner-word-ambiguous",
            f"the owner's reply {decision.reply} adds words to the settings. "
            "They can change a choice, so the labels alone prove no setting",
            "read his words on that block and ask only for the settings still missing. "
            "Use the new reply with --reply",
        )
    quote = first_settings.quote(
        question, answer.selected, decision.what, decision.chose
    )
    return (block, quote) if quote else None


@dataclass(frozen=True, slots=True)
class Choice:
    """The decision whose proof we want from the owner's Inbox reply."""

    reply: str
    what: str
    chose: str

    def proofs(
        self, act: Act, sent: list[Sent], messages: dict[str, Messages]
    ) -> list[OwnerWord]:
        """One proof per matching ask. Two would leave the receipt ambiguous."""
        answers = (
            self.proof(act, ask, receipt, messages[receipt.thread_id])
            for ask, receipt in sent
        )
        return [answer for answer in answers if answer is not None]

    def picked(
        self, ask: Ask, put: Put, message: ThreadMessage
    ) -> tuple[Put, str] | None:
        """A group never borrows a pick or a note from a different block."""
        labeled = self.what in first_settings.LABELS
        groups = [one for one in ask.questions if first_settings.group(one)]
        if labeled and groups:
            if len(groups) != 1:
                return None
            return setting(groups[0], put, message, self)
        answers = word_reply.answers(put, message, self.reply)
        picks = tuple(
            pick for answer in answers for pick in word_reply.picks_of(answer)
        )
        words = (*picks, *word_reply.note_of(answers, proves=not labeled))
        return (put, self.chose) if self.chose in map(folded, words) else None

    def proof(
        self, act: Act, ask: Ask, receipt: Receipt, thread: Messages
    ) -> OwnerWord | None:
        """Check his answer on this ask against its receipt and the author's own message."""
        message = thread.get(receipt.message_id)
        if message is None:
            return None
        put = Put(thread_id=receipt.thread_id, message_id=receipt.message_id)
        pick = self.picked(ask, put, message)
        if pick is None:
            return None
        block, quote = pick
        return word_reply.word_of(
            replace(act, since=message.created_at, pick=quote),
            block,
            word_reply.his_reply(act, self.reply, thread.get(self.reply)),
            word_reply.answers(block, message, self.reply),
        )


@dataclass(frozen=True, slots=True)
class Reply:
    """A reply on the task's asks to check on each try of the decision's write."""

    reply: str
    replies: Replies

    def messages(self, sent: list[Sent]) -> dict[str, Messages]:
        """Index the messages of each thread once, keeping the threads apart."""
        threads = {receipt.thread_id for _, receipt in sent}
        return {
            thread: {one.id: one for one in self.replies.thread(thread).messages}
            for thread in sorted(threads)
        }

    def proved(self, act: Act, *, task: Task, what: str) -> OwnerWord:
        """The one ask of this task whose answer proves the decision."""
        sent = [(ask, ask.receipt) for ask in task.asks if ask.receipt is not None]
        if not sent:
            raise refused(
                task, self.reply, f"no ask of {task.slug} reached the owner's Inbox"
            )
        decision = Choice(
            reply=self.reply, what=folded(what), chose=folded(act.pick or "")
        )
        found = decision.proofs(act, sent, self.messages(sent))
        if not found:
            raise refused(
                task,
                self.reply,
                f"no answer on the task proves {act.pick!r} for {what}",
            )
        if len(found) > 1:
            raise refused(
                task,
                self.reply,
                f"two asks give the same choice {act.pick!r} for {what}",
            )
        return found[0]
