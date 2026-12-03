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
DOOR_CLOSED = (
    "The board's door to the tailnet is closed, so this message has no link to the board: "
    "the owner opens the door with `/lem serve tailscale`."
)


class Material(Frozen, frozen=True, kw_only=True):
    """The plan path to attach, the breaker text to show above the question, the criteria that
    wait for his yes with the lines of their grilling and the path of their copy to attach, and
    the documents of a merge to attach, each with what it is (the merge agent's review, the
    event of each pick by time). The criteria and the agents' words of their grilling stand in
    the message as their own Markdown, each line that would open a block of the Inbox changed
    (`criteria.unblocked`), and Lem's check of open fences, where the session's command takes
    `criteria.md`, keeps Lem's question a card; any other document's own Markdown never stands
    in the message, where an open fence or a block of its own could eat or add a question."""

    plan: str | None = None
    breaker: str | None = None
    criteria: str | None = None
    copy: str | None = None
    grilled: str | None = None
    files: tuple[tuple[str, str], ...] = ()

    def above(self) -> str | None:
        """The text above the question: the criteria, or the breaker's document."""
        return self.criteria or self.breaker

    def paths(self) -> tuple[str, ...]:
        """The documents to attach: those that are files, as one refused file refuses the
        whole send."""
        paths = (path for _, path in self.files)
        return tuple(path for path in paths if Path(path).is_absolute())

    def named(self) -> tuple[str, ...]:
        """The line above the question that names each document: attached, or missing, as the
        question still goes out for the merge that waits for him."""
        return tuple(map(named_line, self.files))


def named_line(document: tuple[str, str]) -> str:
    """One document of a merge in one line: attached, or missing from the task's folder."""
    what, path = document
    name = Path(path).name
    if Path(path).is_absolute():
        return f"Attached: {what}, `{name}`."
    return (
        f"Missing: {what}, `{name}`, is not in the task's folder; the question goes out "
        "all the same, as the merge waits for the owner."
    )


def message(
    wait: Wait,
    found: RowFacts,
    project: str,
    link: str | None,
    written: Material,
) -> Entry:
    """Build the note or question and include the task's own board link, or, while the
    board's door to the tailnet is closed (`link` None), the line that says how to open it: the
    board's own address is the Mac's, which the owner's phone cannot open."""
    attachment = written.plan if wait.session and wait.kind == "plan" else None
    words = words_of(wait, found, written)
    key = f"lem-{wait.key}-{token_hex(6)}"
    board = DOOR_CLOSED if link is None else f"[Open the task on the board]({link})"
    payload = Payload(
        body=f"{words}\n\n{board}",
        idempotency_key=key,
        project_path=project,
        thread=wait.task,
        subject=f"{wait.task}: {wait.kind}",
        attachments=(*filter(None, (attachment, written.copy)), *written.paths()),
    )
    return Entry(wait=wait, key=key, payload=payload)


def words_of(wait: Wait, found: RowFacts, written: Material) -> str:
    """The question with the text above it, or the note where no session answers."""
    if not wait.session:
        return note.note(found)
    plan = written.plan if wait.kind == "plan" else None
    words = body.question(found, plan)
    parts = [written.above(), written.grilled, *written.named(), words]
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
