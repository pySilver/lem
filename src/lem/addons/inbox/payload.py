"""Prepare a message before saving it, and withdraw with its own stable key."""

from pathlib import Path
from secrets import token_hex
from typing import TYPE_CHECKING

from lem.addons.inbox import body, note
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
    """The plan path to attach, the breaker text to show above the question, the criteria that
    wait for his yes, and the documents of a merge to attach, each with what it is (the merge
    agent's review, the event of each pick by time): a document's own Markdown never stands in
    the message, where an open fence or a block of its own could eat or add a question."""

    plan: str | None = None
    breaker: str | None = None
    criteria: str | None = None
    files: tuple[tuple[str, str], ...] = ()

    def above(self) -> str | None:
        """The text above the question: the criteria, or the breaker's document."""
        return self.criteria or self.breaker

    def paths(self) -> tuple[str, ...]:
        """The documents to attach."""
        return tuple(path for _, path in self.files)

    def named(self) -> tuple[str, ...]:
        """The line above the question that names each attached document."""
        return tuple(
            f"Attached: {what}, `{Path(path).name}`." for what, path in self.files
        )


def message(
    wait: Wait,
    found: RowFacts,
    project: str,
    link: str,
    written: Material,
) -> Entry:
    """Build the note or question and include the task's own board link."""
    attachment = written.plan if wait.session and wait.kind == "plan" else None
    words = words_of(wait, found, written)
    key = f"lem-{wait.key}-{token_hex(6)}"
    payload = Payload(
        body=f"{words}\n\n[Open the task on the board]({link})",
        idempotency_key=key,
        project_path=project,
        thread=wait.task,
        subject=f"{wait.task}: {wait.kind}",
        attachments=(*filter(None, (attachment,)), *written.paths()),
    )
    return Entry(wait=wait, key=key, payload=payload)


def words_of(wait: Wait, found: RowFacts, written: Material) -> str:
    """The question with the text above it, or the note where no session answers."""
    if not wait.session:
        return note.note(found)
    plan = written.plan if wait.kind == "plan" else None
    words = body.question(found, plan)
    parts = [written.above(), *written.named(), words]
    return "\n\n".join(part for part in parts if part)


def withdrawal(entry: Entry, *, replaced: bool, taken: str | None = None) -> Payload:
    """Withdraw the same question as the session that sent it: with the line of what Lem
    took when a pick by time answered it (`taken`)."""
    message_id = entry.sent.message_id if entry.sent else ""
    said = REPLACED if replaced else WITHDRAWN
    return Payload(
        body=taken or said,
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
