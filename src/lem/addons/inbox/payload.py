"""Prepare a message before saving it, and withdraw with its own stable key. A pending send is
retried with its first payload and key (`rules.pending`), or, after the Inbox refused one of its
attachments, without it (`refused.py`)."""

from typing import TYPE_CHECKING

from lem.addons.inbox import alone_plan, body, framed, note, refused
from lem.addons.inbox.messages import Payload
from lem.addons.inbox.parts import Attached, Pictures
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
    """The plan path to attach, the breaker text to show above the question, and of a merge the
    files to attach, each with what it is (the merge agent's review, an event document, the
    explainer page), the `Missing:` line of a part with no file, and the pictures of the task's
    `media/` folder to show in the text. No document's own Markdown stands in the message but
    the breaker's, where an open fence or a block of its own could eat or add a question. The
    parts above the plan's question in a task that went alone are Lem's own lines from the
    task's record, each line that would open a block unblocked (`alone_plan.py`)."""

    plan: str | None = None
    breaker: str | None = None
    files: tuple[Attached, ...] = ()
    missing: tuple[str, ...] = ()
    pictures: Pictures = Pictures()

    def paths(self) -> tuple[str, ...]:
        """The files to attach: those that pass the Inbox's checks, as one refused file refuses
        the whole send."""
        found = (one.part.path for one in self.files)
        return tuple(path for path in found if path)

    def named(self) -> tuple[str, ...]:
        """The line above the question that names each file: attached, or missing with why, as
        the question still goes out for the merge that waits for him; then the `Missing:` line
        of each part that has no file (the explainer page that was not made)."""
        return (*map(framed.named, self.files), *self.missing)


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
    key = refused.fresh(wait)
    board = DOOR_CLOSED if link is None else f"[Open the task on the board]({link})"
    payload = Payload(
        body=f"{words}\n\n{board}",
        idempotency_key=key,
        project_path=project,
        thread=wait.task,
        subject=f"{wait.task}: {wait.kind}",
        attachments=(*((attachment,) if attachment else ()), *written.paths()),
    )
    return Entry(wait=wait, key=key, payload=payload)


def words_of(wait: Wait, found: RowFacts, written: Material) -> str:
    """The question with the text above it and the pictures in and under it, or the note where
    no session answers, with the same parts around it."""
    parts = asked(wait, found, written) if wait.session else noted(found, written)
    under = framed.under(written.pictures)
    return "\n\n".join(part for part in (*parts, *under) if part)


def asked(wait: Wait, found: RowFacts, written: Material) -> tuple[str | None, ...]:
    """The breaker's document, of a plan in a task that went alone the options Lem took for
    the owner, the criteria and the other decisions (`alone_plan.py`), the line of each file,
    and the question with its pairs."""
    planned = wait.kind == "plan"
    plan = written.plan if planned else None
    said = body.question(found, plan, framed.places(written.pictures))
    alone = alone_plan.parts(found) if planned else ()
    return (written.breaker, *alone, *written.named(), said)


def noted(found: RowFacts, written: Material) -> tuple[str, ...]:
    """The line of each file, the note, and the pairs under it."""
    pairs = framed.places(written.pictures)
    return (*written.named(), note.note(found), pairs)


def withdrawal(entry: Entry, *, replaced: bool) -> Payload:
    """Withdraw the same question as the session that sent it."""
    message_id = entry.sent.message_id if entry.sent else ""
    said = REPLACED if replaced else WITHDRAWN
    return Payload(
        body=said,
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
