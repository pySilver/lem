"""His Repair whose Inbox reply answers an older question of Lem's in the task's thread, not the
one that waits now: refused with its own code (`OLDER`), which names the question that waits by
its thread and its message, so that the session tells him where to answer.
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.app.owner.word import Act
    from lem.ports.plannotator_messages import Put
    from lem.ports.plannotator_threads import ThreadMessage

# The refusal of his Repair that answers an older question of Lem's, not the one that waits now.
OLDER = "repair-older-offer"


def elsewhere(put: Put, messages: Mapping[str, ThreadMessage], reply: str) -> bool:
    """Whether the reply `reply` sent an answer on a question of another message of the
    thread than Lem's question `put`: an older question, which a newer one replaced."""
    return any(
        block.state == "sent" and block.sent_reply_id == reply
        for message in messages.values()
        if message.id != put.message_id
        for block in message.questions
    )


def older(act: Act, put: Put, reply: str) -> Refusal:
    """The refusal of his Repair whose reply `reply` answers an older question of Lem's: it
    names the question that waits now, `put`, by its thread and its message."""
    return Refusal(
        OLDER,
        f"the owner's reply {reply} answers an older question of Lem's on {act.what}, for a "
        f"review that no longer counts: no builder starts. The question that waits now is "
        f"message {put.message_id} of the Inbox thread {put.thread_id}",
        f"tell the owner in the Inbox thread of {act.task} that his answer was for an older "
        f"review, with the link of message {put.message_id}, and wait for his answer there",
    )
