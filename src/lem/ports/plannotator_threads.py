"""A thread of the Inbox as `plannotator inbox call read_thread` gives it with a `thread_id` and
`format: "full"`: its id and every message, oldest first, each with the moment the Inbox took it
(`created_at`) (Plannotator's `packages/server/inbox-mcp.ts`, read_thread's `format: "full"`).
The list of the threads is `plannotator_list.py`."""

from typing import Literal

from lem.records.base import Frozen, Moment


class Author(Frozen, frozen=True, kw_only=True):
    """Who wrote a message: the person, or an agent, with the agent's host (`claude-code`) and
    its session's id when the Inbox knows the session that sent it, as it does for a send from
    a shell that names one (`PLANNOTATOR_SESSION_TAG`, Plannotator's
    `apps/hook/server/inbox-call-command.ts`, `inboxCallerOf`)."""

    kind: Literal["person", "agent"]
    host: str | None = None
    session: str | None = None


class ThreadAnswer(Frozen, frozen=True, kw_only=True):
    """The owner's answer to one question block as the Inbox keeps it (`QuestionAnswer` of
    Plannotator's `packages/core/question-block.ts`, at the tag `v0.29.18`): the labels he
    picked, his own words for a choice (`other`), his words for a question in words (`text`),
    his note, and whether he skipped it."""

    selected: tuple[str, ...] = ()
    other: str | None = None
    text: str | None = None
    note: str | None = None
    skipped: bool = False


class ThreadQuestion(Frozen, frozen=True, kw_only=True):
    """One question block of a message: its key, its state in the Inbox (`open`, `picked`,
    `sent`, `closed`, `superseded`, `answered_in_reply`; `superseded` once a later message
    named it in `supersedes`, read from a run of 0.29.18 on 2026-12-04), its prompt, his answer
    once he picked one, and the reply that sent it (`InboxQuestion` of
    `packages/core/inbox-types.ts`, `v0.29.18`). Only a `sent` answer is his: a `picked` one he
    has not sent yet."""

    key: str
    state: str
    prompt: str | None = None
    answer: ThreadAnswer | None = None
    sent_reply_id: str | None = None


class Attachment(Frozen, frozen=True, kw_only=True):
    """A file a message attaches, by its absolute path as the Inbox keeps it (a run of 0.29.18
    on 2026-12-04 gave the path with its links resolved, `/private/tmp/...` for `/tmp/...`)."""

    path: str


class ThreadMessage(Frozen, frozen=True, kw_only=True):
    """One message of a thread: its id, who wrote it, its text, the message it answers, the
    moment the Inbox took it, its question blocks (none in a message with no block, where the
    Inbox gives none), and the files it attaches."""

    id: str
    author: Author
    body: str
    reply_to: str | None
    created_at: Moment
    questions: tuple[ThreadQuestion, ...] = ()
    attachments: tuple[Attachment, ...] = ()


class Thread(Frozen, frozen=True, kw_only=True):
    """A thread: its id, and every message."""

    thread_id: str
    messages: tuple[ThreadMessage, ...]


class ThreadRead(Frozen, frozen=True, kw_only=True):
    """What `read_thread` prints for one thread."""

    thread: Thread
