"""The `Plannotator` port a test holds: it keeps the pages and the messages it was given, and
answers as the test says.

A page's end is the one the test set for the page's name, or None while it has none (the page
still runs); a decision the page printed while its program still runs is `on_disk`. It holds
the port's rules that need no program: the heading of its own, and no Inbox call when the Inbox
does not run, with the adapter's code.

Its Inbox holds the rules a run of Plannotator 0.29.18 showed on 2026-12-04, in a data folder of
its own (`tests/contract/test_plannotator.py`, read at 2b0b24b0c, which no test runs now): a
message is filed under the session the shell names (`session`), a second send with the same
idempotency key returns the first message, and the same key with another body is refused; so
`messages` holds each message once, and `sends` holds each call of `send` as it came, one that
returned the first message or was refused too, which is how a case tells a second send from a
second message; each question block gets a key in its message, and a revision, 0 when it is
asked and one more at each pick, send or replace. A message goes to the thread of the message
it replies to (`reply_to`), else to the thread of its name.

`supersedes` holds the rules of Plannotator 0.29.42 (its `planSupersede`, read in the installed
binary on 2026-12-18): a ref `MESSAGE` names each question of that message, `MESSAGE/KEY` one
question, and `MESSAGE/KEY@N` one question at its revision `N`. A plain ref (no `@N`) to a
question the owner picked and did not send refuses the whole send with the code
`invalid_supersedes`, one sentence for each such question that ends with the id to replace it
on purpose, `["MESSAGE/KEY@N"]`; a `@N` ref at the question's revision replaces it, picked or
not, and one whose revision moved refuses the whole send "since you asked, so it was not
replaced". A refusal names the thread's open questions at its end, and changes nothing. A ref
to a question that no longer waits, and a whole-message ref whose message has no open question,
is skipped, and the send goes. A line `Replaces: ID, ID`
of a question block does the same to each question it names by `MESSAGE/KEY`, as the Inbox's own
rule says (`plannotator inbox --help`, "Only in the Inbox"); an id there that names no question
of the message's thread refuses the whole send with the code `invalid_supersedes`, in the fake's
own words, and changes nothing. A thread gives each
message's attachments by their paths, as `read_thread` does, and the moment the Inbox took each
message
(`created_at`): the fake's clock, a minute later for each message, or the moment the test gives
the owner's reply. The owner's reply is `owner_reply`; his answers sent in a reply are
`owner_answers`, which the thread then gives each question as the Inbox's record does (`state`
`sent`, its `answer` and the reply that sent it), and his pick not yet sent is `owner_picks`.
The list of the threads (`listed`) gives each thread by its name, the owner's last message in
it, newest activity first, up to the limit asked, and keeps each limit asked (`lists`).

It names the records that step 3 of the plan of 2026-12-03 adds to the port (`Asked`,
`Attachment`, `ThreadAnswer`, `ThreadQuestion`) through their modules, so that a case of that
step, laid over the commit before it by the check of the criteria, fails at the import of the
code it tests, not at this fake. The list's row (`ThreadRow`), which the plan of 2026-12-05 adds,
is imported only where a row is built, for the same reason: a case of that plan that lists no
thread fails on its own unit, not at this fake.
"""

import re
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel.errors import Fault, Refusal
from lem.ports import plannotator_inbox, plannotator_threads
from lem.ports.plannotator import Page, PageFile, Version
from lem.ports.plannotator_inbox import InboxStatus, Message, Sent
from lem.ports.plannotator_threads import Author, Thread, ThreadMessage

if TYPE_CHECKING:
    from lem.ports.plannotator_list import ThreadRow
    from lem.ports.plannotator_pages import AnnotateEnd
    from lem.ports.plannotator_threads import ThreadAnswer, ThreadQuestion

INBOX = "http://localhost:4600"
# The line that opens a question block, and the first line of words after it.
OPENER = re.compile(
    r"^:::question(?:-multi|-text)?[ \t]*\n+(?P<prompt>.*)$", re.MULTILINE
)
# The lines of a question block after its opener, up to its closing line or the next block.
BLOCK = re.compile(
    r"^:::question(?:-multi|-text)?[ \t]*\n(?P<inside>.*?)(?=^:::|\Z)",
    re.MULTILINE | re.DOTALL,
)
# A line of a question block that names the earlier questions it replaces.
REPLACES = re.compile(r"^[ \t]*Replaces:(?P<ids>.*)$", re.MULTILINE)
# The moment of the fake Inbox's first message.
FIRST = datetime(2026, 12, 5, 7, 0, tzinfo=UTC)
# The states of a question that still waits for the owner.
WAITING = frozenset(("open", "picked"))
# The start of every refusal of a send, as the adapter gives it (`plannotator_run.refused`).
SEND_REFUSED = "plannotator inbox call send_message was refused: "
# What a ref `@N` says of its question when its revision moved, by the question's state now
# (Plannotator 0.29.42, `planSupersede`).
MOVED = {
    "picked": "the person has picked an answer to it",
    "sent": "the person has answered it",
    "open": "it has changed",
    "superseded": "it was replaced",
}


@dataclass
class FakePlannotator:
    """Pages and messages in memory, and the owner's answers the test set."""

    inbox_runs: bool = True
    annotate_ends: dict[str, AnnotateEnd] = field(default_factory=dict)
    on_disk: dict[str, AnnotateEnd] = field(default_factory=dict)
    pages: list[tuple[Page, str, bool]] = field(default_factory=list)
    stopped: list[Page] = field(default_factory=list)
    messages: list[tuple[Sent, Message]] = field(default_factory=list)
    sends: list[Message] = field(default_factory=list)
    session: str | None = None
    tailnet: str | None = None
    posts: list[tuple[str, ThreadMessage]] = field(default_factory=list)
    states: dict[str, str] = field(default_factory=dict)
    answers: dict[str, tuple[ThreadAnswer, str | None]] = field(default_factory=dict)
    prompts: dict[str, str] = field(default_factory=dict)
    revisions: dict[str, int] = field(default_factory=dict)
    clock: datetime = FIRST
    lists: list[int] = field(default_factory=list)

    def version(self) -> Version:
        return Version(text="0.29.17", parts=(0, 29, 17))

    def annotate(self, where: PageFile, text: str, *, tailscale: bool) -> Page:
        page = self.page(where)
        if not text.startswith("# ") or not text[2:3].strip():
            raise Fault(
                f"{page.document}: a document Lem writes has a heading of its own"
            )
        self.pages.append((page, text, tailscale))
        return page

    def page(self, where: PageFile) -> Page:
        number = 1 + sum(
            Path(one.document).stem == where.name for one, _, _ in self.pages
        )
        document = Path(where.folder) / f"{where.name}-{number}" / f"{where.name}.md"
        return Page(
            kind="annotate",
            document=str(document),
            url=f"http://localhost:{61200 + len(self.pages)}",
            pid=1000 + len(self.pages),
        )

    def annotated(self, page: Page, seconds: float) -> AnnotateEnd | None:
        return self.annotate_ends.get(Path(page.document).stem)

    def decided(self, page: Page) -> AnnotateEnd | None:
        return self.on_disk.get(Path(page.document).stem)

    def stop(self, page: Page) -> None:
        self.stopped.append(page)

    def status(self) -> InboxStatus:
        state = "running" if self.inbox_runs else "stopped"
        url = INBOX if self.inbox_runs else None
        return InboxStatus(
            state=state,
            running=self.inbox_runs,
            url=url,
            tailnet_url=self.tailnet if self.inbox_runs else None,
            version="0.29.17",
        )

    def running(self) -> None:
        if not self.inbox_runs:
            raise Refusal(
                "plannotator-no-inbox",
                "the Plannotator Inbox does not run (its state is stopped)",
                "the owner starts it with plannotator inbox --open, then run this again",
            )

    def send(self, message: Message) -> Sent:
        self.sends.append(message)
        self.running()
        key = message.idempotency_key
        first = next(
            (pair for pair in self.messages if key and pair[1].idempotency_key == key),
            None,
        )
        if first is not None:
            if first[1] != message:
                raise Refusal(
                    "plannotator-idempotency_key_reused",
                    "plannotator inbox call send_message was refused: This "
                    "idempotency_key was already used for a different message.",
                    "read Plannotator's words",
                )
            return replace(first[0], replayed=True)
        return self.posted(message)

    def posted(self, message: Message) -> Sent:
        message_id = f"msg_{len(self.messages) + len(self.posts) + 1}"
        found_thread = self.thread_of(message)
        thread_id = found_thread or message_id
        asked = tuple(
            plannotator_inbox.Asked(key=f"q-{number}", prompt=found["prompt"].strip())
            for number, found in enumerate(OPENER.finditer(message.body), start=1)
        )
        replaced = self.replaced_of(message.body, thread_id)
        superseded = self.superseded_of(message.supersedes, thread_id)
        for named in (*superseded, *replaced):
            self.withdrawn(named)
        sent = Sent(
            message_id=message_id,
            thread_id=thread_id,
            new_thread=found_thread is None,
            url=f"{INBOX}/t/{thread_id}",
            questions=asked,
            replayed=False,
        )
        for one in asked:
            self.states[f"{message_id}/{one.key}"] = "open"
            self.prompts[f"{message_id}/{one.key}"] = one.prompt
            self.revisions[f"{message_id}/{one.key}"] = 0
        author = Author(
            kind="agent",
            host="claude-code" if self.session else None,
            session=self.session,
        )
        shown = ThreadMessage(
            id=message_id,
            author=author,
            body=message.body,
            reply_to=message.reply_to,
            created_at=self.ticked(None),
            attachments=tuple(
                plannotator_threads.Attachment(path=one) for one in message.attachments
            ),
        )
        self.messages.append((sent, message))
        self.posts.append((thread_id, shown))
        return sent

    def replaced_of(self, body: str, thread_id: str) -> tuple[str, ...]:
        """The questions `MESSAGE/KEY` that the `Replaces:` lines of the question blocks of
        `body` name; refused, as the Inbox refuses the whole send, when one names no question
        of the thread `thread_id`, which a message that starts a thread does not hold yet."""
        named = tuple(
            part.strip()
            for block in BLOCK.finditer(body)
            for line in REPLACES.finditer(block["inside"])
            for part in line["ids"].split(",")
            if part.strip()
        )
        messages = {
            sent.message_id for sent, _ in self.messages if sent.thread_id == thread_id
        }
        known = {name for name in self.states if name.split("/")[0] in messages}
        stray = [one for one in named if one not in known]
        if stray:
            waiting = [
                name for name in known if self.states[name] in {"open", "picked"}
            ]
            raise Refusal(
                "plannotator-invalid_supersedes",
                "plannotator inbox call send_message was refused: Replaces: "
                f"{', '.join(stray)} names no question of this thread; its open "
                f"questions: {', '.join(waiting) or 'none'}.",
                "read Plannotator's words",
            )
        return named

    def thread_of(self, message: Message) -> str | None:
        """The thread `message` lands in: that of the message it replies to, else the one of
        its name; None for a message that starts a thread."""
        replied = (thread for thread, one in self.posts if one.id == message.reply_to)
        named = (
            sent.thread_id
            for sent, one in self.messages
            if one.thread == message.thread
        )
        return next(replied, None) or next(named, None)

    def superseded_of(self, refs: tuple[str, ...], thread_id: str) -> tuple[str, ...]:
        """The questions `MESSAGE/KEY` that the refs `refs` of `supersedes` replace; refused, as
        Plannotator 0.29.42 refuses the whole send, for a plain ref to a question the owner
        picked, and for a ref `@N` whose question's revision moved."""
        problems: list[str] = []
        named: list[str] = []
        for ref in refs:
            target, _, revision = ref.partition("@")
            message_id = target.split("/")[0]
            found = [
                name
                for name in self.states
                if name == target
                or (target == message_id and name.startswith(f"{target}/"))
            ]
            if revision:
                moved = [one for one in found if self.revisions[one] != int(revision)]
                problems.extend(self.moved_of(ref, one) for one in moved[:1])
                if moved:
                    continue
            else:
                picked = [one for one in found if self.states[one] == "picked"]
                problems.extend(self.picked_of(ref, one) for one in picked)
                if picked:
                    continue
            named.extend(one for one in found if self.states[one] in WAITING)
        if problems:
            raise Refusal(
                "plannotator-invalid_supersedes",
                f"{SEND_REFUSED}{' '.join(problems)} Nothing was sent. "
                f"{self.listing_of(thread_id)}",
                "read Plannotator's words",
            )
        return tuple(named)

    def moved_of(self, ref: str, name: str) -> str:
        """Plannotator's sentence for the ref `ref` with a revision its question `name` no
        longer has."""
        did = MOVED.get(self.states[name], "it was closed")
        return (
            f"supersedes {ref}: {did} since you asked, so it was not replaced (that could "
            "lose an answer). Send what you meant to add as a reply in this thread instead: "
            f"reply_to {name.partition('/')[0]}, without supersedes."
        )

    def picked_of(self, ref: str, name: str) -> str:
        """Plannotator's sentence for the plain ref `ref` that names the question `name`,
        which the owner picked and did not send, with its id to replace it on purpose."""
        answer, _ = self.answers[name]
        parts = (*answer.selected, *filter(None, (answer.other, answer.text)))
        what = (
            "to skip it"
            if answer.skipped
            else " and ".join(f'"{part}"' for part in parts) or "an answer"
        )
        return (
            f"supersedes {ref}: the person has picked {what} on {name} and it may still be "
            "sent, so it was not replaced. Send what you meant to add as a reply in this "
            f"thread instead: reply_to {name.partition('/')[0]}, without supersedes. Only if "
            "your work changed the question so that pick no longer fits, replace it on "
            f'purpose with supersedes ["{name}@{self.revisions[name]}"].'
        )

    def listing_of(self, thread_id: str) -> str:
        """The last sentence of a refusal: the open questions of the thread `thread_id`."""
        messages = {
            sent.message_id for sent, _ in self.messages if sent.thread_id == thread_id
        }
        waiting = [
            f"{name} ({self.prompts.get(name, '')})"
            for name, state in self.states.items()
            if state in WAITING and name.split("/")[0] in messages
        ]
        if not waiting:
            return "This thread has no open questions."
        return f"Open questions in this thread: {'; '.join(waiting)}."

    def withdrawn(self, named: str) -> None:
        for name in [
            one for one in self.states if one == named or one.startswith(f"{named}/")
        ]:
            if self.states[name] in WAITING:
                self.states[name] = "superseded"
                self.revised(name)

    def revised(self, name: str) -> None:
        """One more revision of the question `name`."""
        self.revisions[name] = self.revisions.get(name, 0) + 1

    def ticked(self, at: datetime | None) -> datetime:
        """The moment of the next message: `at`, or the clock a minute on."""
        self.clock = at or self.clock + timedelta(minutes=1)
        return self.clock

    def owner_answers(
        self, thread_id: str, answers: dict[str, ThreadAnswer], body: str
    ) -> str:
        """The owner's reply that sends his answers, each named `MESSAGE/KEY`: its id. A
        question that no longer waits keeps its state, as the Inbox lets no answer of it
        go."""
        reply_id = self.owner_reply(thread_id, body)
        for name, answer in answers.items():
            if self.states.get(name) in WAITING:
                self.states[name] = "sent"
                self.answers[name] = (answer, reply_id)
                self.revised(name)
        return reply_id

    def owner_picks(self, name: str, answer: ThreadAnswer) -> None:
        """The owner's pick on the question `MESSAGE/KEY`, which he has not sent yet."""
        self.states[name] = "picked"
        self.answers[name] = (answer, None)
        self.revised(name)

    def owner_reply(
        self,
        thread_id: str,
        body: str,
        reply_to: str | None = None,
        at: datetime | None = None,
    ) -> str:
        """The owner's reply in the thread, at `at` or a minute after the last message: its
        id."""
        reply_id = f"msg_{len(self.messages) + len(self.posts) + 1}"
        said = ThreadMessage(
            id=reply_id,
            author=Author(kind="person"),
            body=body,
            reply_to=reply_to,
            created_at=self.ticked(at),
        )
        self.posts.append((thread_id, said))
        return reply_id

    def thread(self, thread_id: str) -> Thread:
        self.running()
        shown = tuple(
            replace(one, questions=self.asked_of(one.id))
            for thread, one in self.posts
            if thread == thread_id
        )
        return Thread(thread_id=thread_id, messages=shown)

    def listed(self, limit: int) -> tuple[ThreadRow, ...]:
        self.running()
        self.lists.append(limit)
        newest: dict[str, None] = {}
        for thread_id, _ in reversed(self.posts):
            newest.setdefault(thread_id, None)
        return tuple(self.row_of(thread_id) for thread_id in newest)[:limit]

    def row_of(self, thread_id: str) -> ThreadRow:
        from lem.ports import plannotator_list

        named = (
            one.thread for sent, one in self.messages if sent.thread_id == thread_id
        )
        people = [
            one.id
            for thread, one in self.posts
            if thread == thread_id and one.author.kind == "person"
        ]
        return plannotator_list.ThreadRow(
            thread_id=thread_id,
            thread_name=next(named, None),
            last_person_message_id=people[-1] if people else None,
        )

    def asked_of(self, message_id: str) -> tuple[ThreadQuestion, ...]:
        return tuple(
            self.question_of(name, state)
            for name, state in self.states.items()
            if name.split("/")[0] == message_id
        )

    def question_of(self, name: str, state: str) -> ThreadQuestion:
        answer, reply = self.answers.get(name, (None, None))
        return plannotator_threads.ThreadQuestion(
            key=name.split("/")[1],
            state=state,
            prompt=self.prompts.get(name),
            answer=answer,
            sent_reply_id=reply,
        )
