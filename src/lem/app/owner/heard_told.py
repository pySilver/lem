"""The message in the thread of the owner's reply when Lem refuses his word for good: the task
ended, or its merge went its way (`heard.py`, `FINAL`;
`docs/plans/2026-12-06-his-inbox-words-always-answered.md`, criterion 2 and task 2).

Its body is Lem's own fixed text for the refusal's code, with the word and the moment the Inbox
took the reply, never the refusal's own words, and its idempotency key is the reply's and the
code's (`lem-SLUG-heard-REPLY-CODE`). So two takes that refuse the same reply for the same code,
the server's and a session's at once or a take after a stop between the send and the keep of the
reply, send the same message under the same key, and the Inbox gives back the first one
(`plannotator inbox --help`, `idempotency_key`). A later take gives another code only when the
task changed in between (its merge on its way, then merged): its message goes under its own key,
and each message was true when it went.
"""

from datetime import UTC
from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.kernel.errors import Fault, Refusal
from lem.ports.plannotator_inbox import Message

if TYPE_CHECKING:
    from lem.app.asks.inbox_heard import Heard
    from lem.ports.plannotator_messages import Messages

# Why a word refused for good waits for the next take: its message did not go.
UNTOLD = "the message that tells the owner so did not reach his Inbox, and goes at the next take"
# The moment of the reply in the message: the same text in every take, whatever its zone.
STAMP = "%H:%M UTC"
# Lem's text for each refusal for good, by its code.
TOLD = MappingProxyType(
    {
        "ended": (
            'The owner\'s "{word}" of {at} changed nothing, because {slug} ended, and Lem '
            "changes nothing of a task that ended."
        ),
        "merged": (
            'The owner\'s "{word}" of {at} changed nothing, because GitHub merged {slug}.'
        ),
        "merge-on-its-way": (
            'The owner\'s "{word}" of {at} changed nothing, because the merge of {slug} is on '
            "its way to GitHub, and Lem does not take it back."
        ),
    }
)


def message_of(slug: str, heard: Heard, code: str) -> Message:
    """The message that says why the reply `heard` of the task `slug`, refused for good with
    `code`, changed nothing: in the task's thread, as a reply to his."""
    at = heard.at.astimezone(UTC).strftime(STAMP)
    return Message(
        thread=slug,
        body=TOLD[code].format(word=heard.word, at=at, slug=slug),
        reply_to=heard.reply,
        idempotency_key=f"lem-{slug}-heard-{heard.reply}-{code}",
    )


def told(inbox: Messages, slug: str, heard: Heard, code: str) -> str | None:
    """Send the message of the reply `heard` refused for good with `code`: why it did not go,
    or None once the Inbox took it."""
    try:
        inbox.send(message_of(slug, heard, code))
    except (Fault, Refusal) as failed:
        return str(failed)
    return None
