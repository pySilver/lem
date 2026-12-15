"""A task's asks: each question Lem puts to the owner, written once as one Markdown file with
Plannotator's question blocks (`docs/plans/2026-12-04-questions-on-plannotator.md`, "One
question, one record"), in one place (`docs/plans/2026-12-05-one-question-one-place.md`): in a
talk, a line or the criteria shown in the task's session; a page of a talk, and every other ask,
sent to the task's thread in the Plannotator Inbox.

An ask of the Inbox is written with its idempotency key before its send, and gets its receipt
after it, so a send that the Inbox took just before the session stopped comes back as the first
message when it is sent again with the same key, never as a second one. Its sender is the
session that sent it, with that session's Claude Code id, or Lem's server. Each question keeps
its state, and its first answer with where it came from, and the Inbox replies of his that
answered it later and that a take read; each page the ask opened keeps the keys of the questions
it shows, in their order. The effects an answer owes stay due until they ran. The criteria's ask
keeps no answer of its own: it names the wait's question, which holds his answer.

The cards of the release before in the task's `questions` (`records/questions.py`) stay
readable, and no new card is written; `questions` still hold the owner's answer to a hold of his.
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
    """One question block of an ask: its number in the file (1 for the first block), its
    block, its prompt, its option labels and the session's guess (`recommended`, as its
    `Recommended:` line says it), its key in the Inbox's message once the Inbox took it, its
    state, its first answer, and the Inbox replies that a take read for it (`late`): those that
    answered it after it was answered or withdrawn, those that asked for an explainer of its
    page (`model/asks/explain_asked.py`), and those that sent an answer on the card of a version
    of the mockup that answers nothing (`app/asks/took_version.py`), so that no later read gives
    them again;
    `went_alone` when the task's "go alone", or the owner's "busy", of Lem 0.4.26 withdrew it,
    for the pick Lem took in his place, which nothing writes now; and the moment Lem
    withdrew it (`withdrawn`, none for a question a record of Lem 0.4.24 withdrew); and his own
    words for it
    on a page of Lem's that Lem could not take as an answer by itself (`page_words`, a key a
    record of the release before does not have, and reads as None)."""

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
    """One ask: its id, its kind, the path of its file in the task's folder and the digest of
    its text, its first heading, the Inbox thread it goes to and its idempotency key, when it
    was written, its questions, and its receipt once the Inbox took it; then what later steps
    add: the pages it opened, the effects due, the owner's replies Lem handled and those the
    server woke a session for, when the owner closed a page with no answer (`dismissed`), the
    criteria's wait it is bound to, the old card question it asks again (`replaces`), the files
    of the task's folder its message attaches, and the withdrawal decided before the Inbox took
    it, which its receipt puts due (`held_withdrawal`); and whether it reached the owner's
    Inbox, with a question that waited there, after his own yes to the task's criteria, and is
    no criteria's ask and no talk's page (`after_yes`, written by its receipt,
    `model/asks/kept.py`), which stays true after the prune cleared the criteria; and where it
    waits
    (`place`, `model/asks/place.py`): `session` for a line or the criteria of a talk, which nothing
    sends, and `inbox` for every other, which is each ask of the release before; and the number of
    the criterion's change it is about (`change`): the change it asks the owner to confirm
    (`model/asks/change_ask.py`), or the change his No set back, whose new words Lem's question
    after that No asks (`model/asks/change_follow.py`); none for every other ask and for each
    ask of the release before; and the explainer page it carries (`explainer`), the file's name
    in the task's `explainer/` folder (`model/asks/explaining.py`), none for an ask that carries
    none and for each ask of the release before; and, for the moved ask that carries the open
    questions of a talk to the Inbox while the owner is away from the Mac
    (`model/asks/moved.py`), the question each of its questions carries, in their order
    (`moved_from`): the key `ASK/N` of a question of the session, or the `on` of the owner's hold
    of a request or an order; empty for every other ask and for each ask of the release
    before; and whether it is a talk's page (`at_mac`, `model/asks/place.py`): placed in the
    task's Inbox thread, which shows alone over the task's session at the Mac; false for every
    other ask and for each ask of the release before; and the version of the mockup it shows
    (`mockup`), the name of its file at the top of the task's folder (`mockup-1.html`), whose
    answer has its own reading (`model/asks/mockup_end.py`), none for every other ask and for
    each ask of the release before, which reads an ask with the key and leaves it out."""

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
