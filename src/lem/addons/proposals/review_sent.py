"""`review/sent.json` of a review's place: each message of its review thread in one numbered
sequence (the plan of 2026-12-13, `docs/plans/2026-12-13-periodic-review-one-message.md`,
decisions 4, 8 and 13). The place (`review_place.py`) is a repository's state folder with its
thread `proposals-review`, or Lem's home folder with the scan's thread `proposals-scan-review`;
the folder is the one every function here takes (`path_of`).

An entry is of the kind `review` (the questions on the chosen findings), `count` (the retro's count
of builder decisions alone, with no question) or `withdraw` (the message that withdraws the open
questions when no finding is open). Each has its number and its key, `lem-review-HASH-ID-N`,
`HASH` the first characters of the hash of the place's keyed folder (the checkout, or Lem's home
folder), as the told sends of the release before keyed their messages, and `ID` the id of the file
(`Entries.folder_id`), made at random when the file has none and written with its first entry, so
no two messages of a thread share a key, also after the folder is removed and made again (`lem
uninstall` with its all choice, then an install), when `N` starts from 1 again; the key is the
message's idempotency key in the Inbox, and an entry keeps the key it was written with. Each keeps
the name of its thread, which the place gave when it was opened, so its message is made from the
entry alone; an entry the release before wrote has no such key and reads as the repository's
thread, the one thread it knew. A message that follows one that went answers it (`reply_to`), so
the review stays in its one thread also after the owner archived it (`plannotator inbox --help`:
"a send with a resolved thread's name starts a new thread, while `reply_to` still reaches it").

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

A question of the scan's review also names the checkout of its finding (`Asking.checkout`), None in
a repository's review, since two repositories may each hold a finding of one name: the questions
compare by that pair (`Asking.pair`). It keeps the label its page and its prompt name it by,
`NAME in REPOSITORY` (`Asking.label`), as `lem scan review` printed it, so the tell checks the page
against the label the agent was given; a repository's question has none and is named by its
proposal's name (`Asking.shown`). A read of the owner's picks (`review_picks.py`) saves his
answer to each question on that question (`Asking.pick`), and closes each review that was
`replaced` or `withdrawn` when it began (`Entry.closed`): a closed review is read no more. Every
move above keeps both, since it changes an entry with `msgspec.structs.replace`, and only `keyed`
makes the questions anew, with their checkouts, at `went` from `pending`, before any of them can
hold a pick.

No reader of the release before opens `review/` (it globs `night/`, `retros/`, `scans/` and
`told/`), so the structs are not strict: a key a later release adds is read past
(`lem.records.base`). Each write is under the lock of the folder that holds the file,
`reviewer_items.held`, which the caller holds.
"""

import secrets
from functools import partial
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

    from lem.addons.proposals.review_place import Place
    from lem.ports.plannotator_inbox import Asked, Sent

RECORD = "sent.json"
# The characters of the checkout's hash in a key: one repository's apart from another's.
NAMED = 12
# The bytes of a file's id, written as twice as many hex characters: one file apart from the one
# its place held before.
FOLDER_ID = 6
# The review thread of a repository, in its project of the Inbox.
THREAD: Final = "proposals-review"
REVIEW: Final = "review"
CHOSEN: Final = "chosen"
PENDING: Final = "pending"
SENT: Final = "sent"

type Kind = Literal["review", "count", "withdraw"]
type State = Literal["chosen", "pending", "sent", "replaced", "withdrawn", "set aside"]
# A question's finding: the checkout of a question of the scan's review, None in a repository's,
# and the proposal's name.
type Pair = tuple[str | None, str]


class Asking(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """One question of a review: the finding it asks, by its proposal's name, and by the path
    of its checkout as the machine's list gives it in the scan's review, None in a
    repository's; the key the Inbox gave its question block, None until the Inbox took the
    review; the owner's answer to it once a read saved it (`review_saved.py`), None until
    then; and its label in the scan's review, `NAME in REPOSITORY`, None in a repository's."""

    finding: str
    checkout: str | None = None
    key: str | None = None
    pick: Saved | None = None
    label: str | None = None

    @property
    def pair(self) -> Pair:
        """The finding it asks, by its checkout and its proposal's name."""
        return self.checkout, self.finding

    @property
    def shown(self) -> str:
        """What its page and its prompt name its finding by: its label, or its proposal's
        name when it has none."""
        return self.finding if self.label is None else self.label


class Entry(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """One message of the review thread: its kind, number, key, state and day; the name of its
    thread, which the place that opened it gave; a review's questions, and the findings a tell
    left out of it before its send; the message's subject,
    body, the message it answers, withdrawn questions and attachments, written when it is
    `pending`; its explainer and its told files; the Inbox's message, thread and link, once it
    went; the number of the review that replaced it; and whether a read of the owner's picks
    closed it, after which no read looks at it again."""

    kind: Kind
    number: int
    key: str
    state: State
    day: Day
    thread_name: str = THREAD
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

    @property
    def shown(self) -> tuple[str, ...]:
        """What its page names each finding it asks by, in the order of its questions."""
        return tuple(one.shown for one in self.findings)

    @property
    def labeled(self) -> bool:
        """Whether its questions name their findings by their labels: the scan's review."""
        return any(one.label is not None for one in self.findings)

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
        pairs = zip(self.findings, keys, strict=True)
        return tuple(
            Asking(finding=one.finding, checkout=one.checkout, key=key, label=one.label)
            for one, key in pairs
        )

    def asks(self, asked: Iterable[Asking], day: Day) -> bool:
        """Whether it is of `day` and asks the findings of `asked`, by their pairs, in any
        order."""
        mine = {one.pair for one in self.findings}
        return self.day == day and mine == {one.pair for one in asked}


class Entries(Frozen, frozen=True, kw_only=True):
    """Every message of the review thread, oldest first, and the id of the file that holds them,
    which each new key carries: made when the file has none, and kept once it is written."""

    entries: tuple[Entry, ...] = ()
    folder_id: str = msgspec.field(
        default_factory=partial(secrets.token_hex, FOLDER_ID)
    )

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
            return msgspec.structs.replace(self, entries=(*self.entries, entry))
        every = (entry if one.number == entry.number else one for one in self.entries)
        return msgspec.structs.replace(self, entries=tuple(every))

    def aside(self) -> Entries:
        """These entries with each `chosen` review `set aside`: nothing of it reached the
        Inbox."""
        every = (
            msgspec.structs.replace(one, state="set aside")
            if one.state == CHOSEN
            else one
            for one in self.entries
        )
        return msgspec.structs.replace(self, entries=tuple(every))

    def of(self, number: int) -> Entry:
        """The entry of `number`; a fault when there is none."""
        found = next((one for one in self.entries if one.number == number), None)
        if found is None:
            raise Fault(f"the review's sent messages hold no message {number}")
        return found


def path_of(folder: Path) -> Path:
    """The file of the review's messages of the place whose folder is `folder`: a repository's
    state folder, or Lem's home folder."""
    return folder / review_findings.FOLDER / RECORD


def read(folder: Path) -> Entries:
    """Every entry of the file of `folder` as written, none when there is no file."""
    path = path_of(folder)
    try:
        return msgspec.json.decode(path.read_bytes(), type=Entries)
    except FileNotFoundError:
        return Entries()
    except msgspec.DecodeError as error:
        raise Fault(
            f"the record of the review's sent messages {path} does not read"
        ) from error


def write(folder: Path, entries: Entries) -> None:
    """Write the file of `folder` whole, its folder made when it is not there."""
    path = path_of(folder)
    path.parent.mkdir(parents=True, exist_ok=True)
    formatted = msgspec.json.format(msgspec.json.encode(entries), indent=2)
    files.write_whole(path, b"".join((formatted, b"\n")))


def key_of(keyed: Path, folder_id: str, number: int) -> str:
    """The idempotency key of the message `number` of the review thread whose place is keyed
    by the folder `keyed`, a repository's checkout or Lem's home folder, in the file whose id
    is `folder_id`."""
    digest = sha256(str(keyed).encode()).hexdigest()
    named = digest[:NAMED]
    return f"lem-review-{named}-{folder_id}-{number}"


def opened(
    entries: Entries, place: Place, kind: Kind, day: Day, asked: Iterable[Asking] = ()
) -> Entry:
    """A new entry of `kind` after the others in the place `place`, not yet in `entries`: a
    review `chosen` with the findings of `asked`, a count or a withdrawal `pending` with no body
    yet (`pending` writes it)."""
    number = max((one.number for one in entries.entries), default=0) + 1
    return Entry(
        kind=kind,
        number=number,
        key=key_of(place.keyed, entries.folder_id, number),
        state=CHOSEN if kind == REVIEW else PENDING,
        day=day,
        thread_name=place.thread,
        findings=tuple(
            Asking(finding=one.finding, checkout=one.checkout, label=one.label)
            for one in asked
        ),
    )


def chosen(
    entries: Entries, place: Place, asked: tuple[Asking, ...], day: Day
) -> tuple[Entries, Entry]:
    """`entries` with the review that asks the findings of `asked` on `day` `chosen` in the
    place `place`, and that review: the `chosen` one already there when it asks the same
    findings on the same day, else a new one, each other `chosen` review set aside."""
    there = entries.chosen
    if there is not None and there.asks(asked, day):
        return entries, there
    left = entries.aside()
    entry = opened(left, place, REVIEW, day, asked)
    return left.put(entry), entry


def narrowed(entries: Entries, number: int, kept: Iterable[Pair]) -> Entries:
    """`entries` with the `chosen` review `number` asking only the findings whose pairs are in
    `kept`, the others left out (a pick or the judge decided them before its send) and named in
    its `left` as its page names them, so that its page may no longer name them."""
    keep = set(kept)
    entry = entries.of(number)
    asked = tuple(one for one in entry.findings if one.pair in keep)
    left = tuple(one.shown for one in entry.findings if one.pair not in keep)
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
    told files; `message` carries the entry's key as its idempotency key, in the entry's
    thread."""
    if message.idempotency_key != entry.key or message.thread != entry.thread_name:
        raise Fault(
            f"the message of the review's entry {entry.number} carries the key "
            f"{message.idempotency_key} in the thread {message.thread}, not {entry.key} in "
            f"{entry.thread_name}"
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
    """The message of a `pending` or a sent entry, made from the entry alone, under its key, in
    its thread."""
    if entry.body is None:
        raise Fault(f"the review's entry {entry.number} holds no message yet")
    return Message(
        thread=entry.thread_name,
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
