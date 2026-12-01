"""Prepare a message before saving it, and withdraw with its own stable key."""

from secrets import token_hex
from typing import TYPE_CHECKING

from lem.addons.inbox import body, note
from lem.addons.inbox.criteria import Shown
from lem.addons.inbox.messages import Payload
from lem.addons.inbox.records import Entry
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.addons.inbox.records import Wait
    from lem.addons.inbox.source import RowFacts

WITHDRAWN = "This question no longer waits for the owner."
REPLACED = (
    "This question no longer applies. A newer question will follow in this thread."
)


class Material(Frozen, frozen=True, kw_only=True):
    """The plan path to attach, the breaker text to show above the question, the head of the
    merge agent's review, and the criteria that wait for his yes."""

    plan: str | None = None
    breaker: str | None = None
    review: str | None = None
    criteria: Shown | None = None

    def above(self) -> str | None:
        """The text above the question: the breaker's document, or the criteria."""
        if self.criteria is not None:
            return self.criteria.text
        return self.breaker

    def attachment(self, wait: Wait) -> str | None:
        """The file the question attaches: the plan, or the whole criteria when cut."""
        if not wait.session:
            return None
        if wait.kind == "plan":
            return self.plan
        return None if self.criteria is None else self.criteria.attach


def message(
    wait: Wait,
    found: RowFacts,
    project: str,
    link: str,
    written: Material,
) -> Entry:
    """Build the note or question and include the task's own board link."""
    attachment = written.attachment(wait)
    words = words_of(wait, found, written)
    key = f"lem-{wait.key}-{token_hex(6)}"
    payload = Payload(
        body=f"{words}\n\n[Open the task on the board]({link})",
        idempotency_key=key,
        project_path=project,
        thread=wait.task,
        subject=f"{wait.task}: {wait.kind}",
        attachments=(attachment,) if attachment else (),
    )
    return Entry(wait=wait, key=key, payload=payload)


def words_of(wait: Wait, found: RowFacts, written: Material) -> str:
    """The question with the text above it, or the note where no session answers."""
    if not wait.session:
        return note.note(found)
    plan = written.plan if wait.kind == "plan" else None
    words = body.question(found, plan, written.review)
    above = written.above()
    return f"{above}\n\n{words}" if above else words


def withdrawal(entry: Entry, *, replaced: bool) -> Payload:
    """Withdraw the same question as the session that sent it."""
    message_id = entry.sent.message_id if entry.sent else ""
    return Payload(
        body=REPLACED if replaced else WITHDRAWN,
        idempotency_key=f"{entry.key}-withdrawn",
        reply_to=message_id,
        supersedes=(message_id,),
    )


def answered(message_id: str, why: str) -> bool:
    """Only an Inbox refusal about this closed question counts as an answer."""
    sentence = f"supersedes {message_id}: that message has no open question"
    if not why.startswith("invalid_supersedes: "):
        return False
    return f"{sentence}." in why or f"{sentence}s." in why
