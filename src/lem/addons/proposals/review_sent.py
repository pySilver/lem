"""`review/sent.json` of the state folder: each message of the repository's review thread,
`proposals-review`, in one numbered sequence (the plan of 2026-12-13,
`docs/plans/2026-12-13-periodic-review-one-message.md`, decisions 4, 8 and 13).

An entry is of the kind `review` (the questions on the chosen findings), `count` (the retro's count
of builder decisions alone, with no question) or `withdraw` (the message that withdraws the open
questions when no finding is open). Each has its number and its key, `lem-review-HASH-N`, `HASH`
the first characters of the checkout's hash, as the told sends of the release before keyed their
messages, so no two messages of the thread share a key; the key is the message's idempotency key in
the Inbox. A message that follows one that went answers it (`reply_to`), so the review stays in its
one thread also after the owner archived it (`plannotator inbox --help`: "a send with a resolved
thread's name starts a new thread, while `reply_to` still reaches it").

A review moves `chosen` (`lem proposals review` wrote its findings), `pending` (its body and keys
written before the send), `sent` (the Inbox took it), then `replaced` (a newer review went) or
`withdrawn` (a withdrawal went); a `chosen` one that no tell sent is `set aside` when another
review is chosen in its place (other findings, or another day), when `lem proposals review` finds
something else due or a tell writes a count or a withdrawal, or when every finding of it was
decided before its send; chosen again with the same findings on the same day, it stays as it is
(`chosen`). A `count` or a `withdraw` goes only from `pending` to
`sent`. A `pending` entry is sent again as it is, its message rebuilt from the entry alone
(`message_of`), so a send whose reply was lost comes back under the same key with the same body;
but a `pending` review that asks a finding decided since it was written, after an entry that went,
is recorded `sent` from the Inbox's own message of it, or `set aside` when the Inbox holds none
(`review_send.found`).

The current review is the newest `review` in the state `sent`: a count leaves it current, and a
withdrawal ends it, after which no review is current (`Entries.current`). Writing an entry
`sent` makes the rest of those moves at once (`went`).

A read of the owner's picks (`review_picks.py`) saves his answer to each question on that question
(`Asking.pick`), and closes each review that was `replaced` or `withdrawn` when it began
(`Entry.closed`): a closed review is read no more. Every move above keeps both, since it changes an
entry with `msgspec.structs.replace`, and only `keyed` makes the questions anew, at `went` from
`pending`, before any of them can hold a pick.

No reader of the release before opens `review/` (it globs `night/`, `retros/`, `scans/` and
`told/`), so the structs are not strict: a key a later release adds is read past
(`lem.records.base`). Each write is under the records' lock, `reviewer_items.held`, which the
caller holds.
"""

from hashlib import sha256
from typing import TYPE_CHECKING, Final, Literal

import msgspec

from lem.addons.proposals import review_findings
from lem.addons.proposals.review_saved import Saved
from lem.kernel import files
from lem.kernel.errors import Fault
from lem.ports.plannotator_inbox import Message
from lem.records.base import Day, Frozen

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

    from lem.ports.plannotator_inbox import Asked, Sent

RECORD = "sent.json"
# The characters of the checkout's hash in a key: one repository's apart from another's.
NAMED = 12
# The review thread of a repository, in its project of the Inbox.
THREAD: Final = "proposals-review"
REVIEW: Final = "review"
CHOSEN: Final = "chosen"
PENDING: Final = "pending"
SENT: Final = "sent"

type Kind = Literal["review", "count", "withdraw"]
type State = Literal["chosen", "pending", "sent", "replaced", "withdrawn", "set aside"]


class Asking(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """One question of a review: the finding it asks, by its proposal's name, the key the
    Inbox gave its question block, None until the Inbox took the review, and the owner's
    answer to it once a read saved it (`review_saved.py`), None until then."""

    finding: str
    key: str | None = None
    pick: Saved | None = None


class Entry(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """One message of the review thread: its kind, number, key, state and day; a review's
    questions, and the findings a tell left out of it before its send; the message's subject,
    body, the message it answers, withdrawn questions and attachments, written when it is
    `pending`; its explainer and its told files; the Inbox's message, thread and link, once it
    went; the number of the review that replaced it; and whether a read of the owner's picks
    closed it, after which no read looks at it again."""

    kind: Kind
    number: int
    key: str
    state: State
    day: Day
    findings: tuple[Asking, ...] = ()
    left: tuple[str, ...] = ()
    subject: str | None = None
    body: str | None = None
    reply_to: str | None = None
    supersedes: tuple[str, ...] = ()
    attachments: tuple[str, ...] = ()
    explainer: str | None = None
    told: tuple[str, ...] = ()
    message: str | None = None
    thread: str | None = None
    link: str | None = None
    replaced_by: int | None = None
    closed: bool = False

    @property
    def asked(self) -> tuple[str, ...]:
        """The names of the findings it asks, in the order of its questions."""
        return tuple(one.finding for one in self.findings)

    def keyed(self, questions: tuple[Asked, ...]) -> tuple[Asking, ...]:
        """Its questions with the keys the Inbox gave their blocks, `questions` in their order;
        a count's or a withdrawal's, which has none, as they are."""
        if self.kind != REVIEW:
            return self.findings
        if len(questions) != len(self.findings):
            raise Fault(
                f"the Inbox took {len(questions)} questions of the review {self.number}, "
                f"which asks {len(self.findings)}"
            )
        keys = tuple(block.key for block in questions)
        pairs = zip(self.asked, keys, strict=True)
        return tuple(Asking(finding=name, key=key) for name, key in pairs)

    def asks(self, asked: Iterable[str], day: Day) -> bool:
        """Whether it is of `day` and asks the findings `asked`, in any order."""
        return self.day == day and set(self.asked) == set(asked)


class Entries(Frozen, frozen=True, kw_only=True):
    """Every message of the review thread, oldest first."""

    entries: tuple[Entry, ...] = ()

    @property
    def pending(self) -> Entry | None:
        """The oldest entry written whole and not sent yet, of any kind."""
        return next((one for one in self.entries if one.state == PENDING), None)

    @property
    def current(self) -> Entry | None:
        """The newest review the Inbox took that no newer review replaced and no withdrawal
        ended."""
        went = (one for one in self.entries if one.state == SENT)
        reviews = (one for one in went if one.kind == REVIEW)
        return max(reviews, key=lambda one: one.number, default=None)

    @property
    def chosen(self) -> Entry | None:
        """The newest review `lem proposals review` chose that no tell has written yet."""
        waiting = (one for one in self.entries if one.state == CHOSEN)
        return max(waiting, key=lambda one: one.number, default=None)

    def put(self, entry: Entry) -> Entries:
        """These entries with `entry` in the place of the entry of its number, or added after
        the others."""
        if all(one.number != entry.number for one in self.entries):
            return Entries(entries=(*self.entries, entry))
        every = (entry if one.number == entry.number else one for one in self.entries)
        return Entries(entries=tuple(every))

    def aside(self) -> Entries:
        """These entries with each `chosen` review `set aside`: nothing of it reached the
        Inbox."""
        every = (
            msgspec.structs.replace(one, state="set aside")
            if one.state == CHOSEN
            else one
            for one in self.entries
        )
        return Entries(entries=tuple(every))

    def of(self, number: int) -> Entry:
        """The entry of `number`; a fault when there is none."""
        found = next((one for one in self.entries if one.number == number), None)
        if found is None:
            raise Fault(f"the review's sent messages hold no message {number}")
        return found


def path_of(state: Path) -> Path:
    """The file of the review's messages of the state folder `state`."""
    return state / review_findings.FOLDER / RECORD


def read(state: Path) -> Entries:
    """Every entry of the file as written, none when there is no file."""
    path = path_of(state)
    try:
        return msgspec.json.decode(path.read_bytes(), type=Entries)
    except FileNotFoundError:
        return Entries()
    except msgspec.DecodeError as error:
        raise Fault(
            f"the record of the review's sent messages {path} does not read"
        ) from error


def write(state: Path, entries: Entries) -> None:
    """Write the file whole, its folder made when it is not there."""
    path = path_of(state)
    path.parent.mkdir(parents=True, exist_ok=True)
    formatted = msgspec.json.format(msgspec.json.encode(entries), indent=2)
    files.write_whole(path, b"".join((formatted, b"\n")))


def key_of(checkout: Path, number: int) -> str:
    """The idempotency key of the message `number` of the review thread of `checkout`."""
    digest = sha256(str(checkout).encode()).hexdigest()
    named = digest[:NAMED]
    return f"lem-review-{named}-{number}"


def opened(
    entries: Entries, checkout: Path, kind: Kind, day: Day, asked: Iterable[str] = ()
) -> Entry:
    """A new entry of `kind` after the others, not yet in `entries`: a review `chosen` with the
    findings `asked`, a count or a withdrawal `pending` with no body yet (`pending` writes it)."""
    number = max((one.number for one in entries.entries), default=0) + 1
    return Entry(
        kind=kind,
        number=number,
        key=key_of(checkout, number),
        state=CHOSEN if kind == REVIEW else PENDING,
        day=day,
        findings=tuple(Asking(finding=name) for name in asked),
    )


def chosen(
    entries: Entries, checkout: Path, asked: tuple[str, ...], day: Day
) -> tuple[Entries, Entry]:
    """`entries` with the review that asks the findings `asked` on `day` `chosen`, and that
    review: the `chosen` one already there when it asks the same findings on the same day, else
    a new one, each other `chosen` review set aside."""
    there = entries.chosen
    if there is not None and there.asks(asked, day):
        return entries, there
    left = entries.aside()
    entry = opened(left, checkout, REVIEW, day, asked)
    return left.put(entry), entry


def narrowed(entries: Entries, number: int, kept: Iterable[str]) -> Entries:
    """`entries` with the `chosen` review `number` asking only the findings of `kept`, the
    others left out (a pick or the judge decided them before its send) and named in its
    `left`, so that its page may no longer name them."""
    keep = set(kept)
    entry = entries.of(number)
    asked = tuple(one for one in entry.findings if one.finding in keep)
    left = tuple(name for name in entry.asked if name not in keep)
    narrow = msgspec.structs.replace(entry, findings=asked, left=entry.left + left)
    return entries.put(narrow)


def marked(entries: Entries, number: int, state: State) -> Entries:
    """`entries` with the entry `number` in the state `state`, as `set aside`."""
    return entries.put(msgspec.structs.replace(entries.of(number), state=state))


def pending(
    entries: Entries,
    entry: Entry,
    message: Message,
    *,
    explainer: str | None = None,
    told: tuple[str, ...] = (),
) -> tuple[Entries, Entry]:
    """`entries` with `entry` written whole as `pending`, and that entry: its message's subject,
    body, the message it answers, withdrawn questions and attachments, its explainer and its
    told files; `message` carries the entry's key as its idempotency key."""
    if message.idempotency_key != entry.key or message.thread != THREAD:
        raise Fault(
            f"the message of the review's entry {entry.number} carries the key "
            f"{message.idempotency_key} in the thread {message.thread}, not {entry.key} in "
            f"{THREAD}"
        )
    written = msgspec.structs.replace(
        entry,
        state=PENDING,
        subject=message.subject,
        body=message.body,
        reply_to=message.reply_to,
        supersedes=message.supersedes,
        attachments=message.attachments,
        explainer=explainer,
        told=told,
    )
    return entries.put(written), written


def message_of(entry: Entry) -> Message:
    """The message of a `pending` or a sent entry, made from the entry alone, under its key."""
    if entry.body is None:
        raise Fault(f"the review's entry {entry.number} holds no message yet")
    return Message(
        thread=THREAD,
        body=entry.body,
        subject=entry.subject,
        reply_to=entry.reply_to,
        supersedes=entry.supersedes,
        attachments=entry.attachments,
        idempotency_key=entry.key,
    )


def went(entries: Entries, number: int, receipt: Sent) -> Entries:
    """`entries` with the `pending` entry `number` `sent` as the Inbox's `receipt` gives it: its
    message, thread and link, and a review's question keys in the order of its blocks; a review
    replaces the current one, and a withdrawal ends it, a count leaves it current."""
    entry = entries.of(number)
    if entry.state != PENDING:
        raise Fault(f"the review's entry {number} is {entry.state}, not pending")
    current = entries.current
    done = msgspec.structs.replace(
        entry,
        state=SENT,
        findings=entry.keyed(receipt.questions),
        message=receipt.message_id,
        thread=receipt.thread_id,
        link=receipt.url,
    )
    return closed(entries.put(done), current, done)


def closed(entries: Entries, current: Entry | None, done: Entry) -> Entries:
    """`entries` after the entry `done` went: the review `current` before it `replaced` by a
    new review, `withdrawn` by a withdrawal, as it was after a count."""
    if current is None or done.kind == "count":
        return entries
    if done.kind == REVIEW:
        shut = msgspec.structs.replace(
            current, state="replaced", replaced_by=done.number
        )
        return entries.put(shut)
    return entries.put(msgspec.structs.replace(current, state="withdrawn"))
