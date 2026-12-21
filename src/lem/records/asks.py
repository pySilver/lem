"""A task's asks: each question Lem puts to the owner, written once as one Markdown file with
Plannotator's question blocks, in one place: in a talk, a line or the criteria shown in the
task's session; a page of a talk, and every other ask, sent to the task's thread in the
Plannotator Inbox.

Write the key before the send and the receipt after it, so a retry gives back the first message
even if the session stopped between them. Each question keeps its state, and its first answer
with where it came from, and the Inbox replies of his that answered it later and that a take
read; each page the ask opened keeps the keys of the questions it shows, in their order. The
effects an answer owes stay due until they ran. The criteria's ask keeps no answer of its own:
it names the wait's question, which holds his answer.

The cards of the release before in the task's `questions` (`records/questions.py`) stay
readable, and no new card is written; `questions` still hold the owner's answer to a hold of
his.
"""

from typing import Literal, get_args

from lem.records.ask_steps import Due, HeldWithdrawal, Page, PageWords
from lem.records.base import Frozen, Moment, TaskPath

# A page opens at the Mac; a line is one line in the terminal with the thread's link.
type Kind = Literal["page", "line"]
# Plannotator's three blocks: one pick, any number of picks, words.
type Block = Literal["question", "question-multi", "question-text"]
type State = Literal["open", "answered", "withdrawn"]
type Source = Literal["page", "inbox", "typed"]
# Where an ask waits: in the task's session (a talk's line or criteria), or in the task's thread
# in the Inbox.
type Place = Literal["session", "inbox"]
SOURCES: tuple[Source, ...] = get_args(Source.__value__)


class Answer(Frozen, frozen=True, kw_only=True):
    """The owner's first answer to one question: his pick or his words, the labels he picked
    (none for words), his note, where it came from, when Lem wrote it (`at`), the page or the
    Inbox reply that carried it, and the moment the Inbox took that reply (`sent_at`, the
    reply's `created_at`), none for an answer with no Inbox reply."""

    words: str
    picked: tuple[str, ...] = ()
    note: str | None = None
    source: Source
    at: Moment
    page: int | None = None
    reply: str | None = None
    sent_at: Moment | None = None


class Question(Frozen, frozen=True, kw_only=True):
    """A block keeps its first answer. `late` keeps replies already read, including requests for an
    explainer and replies to a mockup version, so none comes back twice. `page_words` keeps
    words Lem could not take alone. Older records can lack the withdrawal time or name a
    `went_alone` pick.
    """

    number: int
    block: Block
    prompt: str
    options: tuple[str, ...] = ()
    recommended: str | None = None
    key: str | None = None
    state: State = "open"
    answer: Answer | None = None
    late: tuple[str, ...] = ()
    # Written by "go alone" and "busy" up to 0.4.27, read by no code now; 0.4.29 or later may
    # drop it.
    went_alone: bool = False
    withdrawn: Moment | None = None
    page_words: PageWords | None = None


class Sender(Frozen, frozen=True, kw_only=True):
    """Who sent an ask: a session of the task, with its name when its shell gave one (Claude
    Code's `CLAUDE_CODE_SESSION_ID`, or `codex:` and the Codex thread's id; the key keeps its
    name of the release before), or Lem's server."""

    by: Literal["session", "server"]
    claude: str | None = None


class Receipt(Frozen, frozen=True, kw_only=True):
    """The Inbox's receipt of an ask: its message, its thread, the thread's address, when it
    reached the owner's Inbox (Lem's clock before a first send; for a send the Inbox returned
    from before, the `created_at` of that message, `app/asks/send.py`), and who sent it."""

    message_id: str
    thread_id: str
    url: str
    at: Moment
    sender: Sender


class CriteriaWait(Frozen, frozen=True, kw_only=True):
    """The criteria's wait an ask is bound to: the id of the wait's question, which holds the
    owner's answer, and the mark of the bytes the ask shows (`digest.shown`)."""

    question: str
    shown: str


class Ask(Frozen, frozen=True, kw_only=True):
    """An ask binds the file and its digest to its questions, place and receipt. The receipt puts
    `held_withdrawal` due and keeps `after_yes` past the prune. `moved_from` ties each moved
    question to its original in order (`model/asks/moved.py`). A talk's `at_mac` page still goes
    to the Inbox. `put_again` marks a version whose card the take withdrew at a void answer.
    """

    id: str
    kind: Kind
    path: TaskPath
    digest: str
    title: str
    thread: str
    idempotency_key: str
    asked: Moment
    questions: tuple[Question, ...]
    receipt: Receipt | None = None
    pages: tuple[Page, ...] = ()
    due: tuple[Due, ...] = ()
    handled: tuple[str, ...] = ()
    woken: tuple[str, ...] = ()
    dismissed: Moment | None = None
    criteria: CriteriaWait | None = None
    replaces: str | None = None
    attachments: tuple[TaskPath, ...] = ()
    held_withdrawal: HeldWithdrawal | None = None
    after_yes: bool = False
    place: Place = "inbox"
    change: int | None = None
    explainer: str | None = None
    moved_from: tuple[str, ...] = ()
    at_mac: bool = False
    mockup: str | None = None
    put_again: bool = False
