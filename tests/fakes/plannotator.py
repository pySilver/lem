"""The `Plannotator` port a test holds: it keeps the pages, the messages and the cards it was
given, and answers as the test says.

A page's end is the one the test set for the page's name, or None while it has none (the page
still runs); a decision the page printed while its program still runs is `on_disk`. It holds the port's rules that need no program: the heading of its own, and no
Inbox or card call when the Inbox does not run or the Board is off, each with the adapter's code.

Its Inbox holds the rules a run of Plannotator 0.29.18 showed on 2026-12-04, in a data folder of
its own (`tests/contract/test_plannotator.py`): a message is filed under the session the shell
names (`session`), a second send with the same idempotency key returns the first message, and
the same key with another body is refused; each question block gets a key in its message, and
`supersedes` makes a question `superseded` while it is open or picked, and leaves a sent one as it
is. A thread gives each message's attachments by their paths, as `read_thread` does. The owner's
reply is `owner_reply`; his answers sent in a reply are `owner_answers`, which
the thread then gives each question as the Inbox's record does (`state` `sent`, its `answer` and
the reply that sent it), and his pick not yet sent is `owner_picks`.

It names the records that step 3 of the plan of 2026-12-03 adds to the port (`Asked`,
`Attachment`, `ThreadAnswer`, `ThreadQuestion`) through their modules, so that a case of that
step, laid over the commit before it by the check of the criteria, fails at the import of the
code it tests, not at this fake.
"""

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel.errors import Fault, Refusal
from lem.ports import plannotator_inbox, plannotator_threads
from lem.ports.plannotator import Page, PageFile, Version
from lem.ports.plannotator_cards import Card, CardList, Column, NewCard
from lem.ports.plannotator_inbox import (
    Capabilities,
    InboxStatus,
    Message,
    Sent,
    Switch,
    Switches,
)
from lem.ports.plannotator_threads import Author, Thread, ThreadMessage

if TYPE_CHECKING:
    from lem.ports.plannotator_pages import AnnotateEnd
    from lem.ports.plannotator_threads import ThreadAnswer, ThreadQuestion

INBOX = "http://localhost:4600"
# The line that opens a question block, and the first line of words after it.
OPENER = re.compile(
    r"^:::question(?:-multi|-text)?[ \t]*\n+(?P<prompt>.*)$", re.MULTILINE
)


@dataclass
class FakePlannotator:
    """Pages, messages and cards in memory, and the owner's answers the test set."""

    inbox_runs: bool = True
    board_on: bool = True
    annotate_ends: dict[str, AnnotateEnd] = field(default_factory=dict)
    on_disk: dict[str, AnnotateEnd] = field(default_factory=dict)
    pages: list[tuple[Page, str, bool]] = field(default_factory=list)
    stopped: list[Page] = field(default_factory=list)
    messages: list[tuple[Sent, Message]] = field(default_factory=list)
    board: dict[str, Card] = field(default_factory=dict)
    session: str | None = None
    tailnet: str | None = None
    posts: list[tuple[str, ThreadMessage]] = field(default_factory=list)
    states: dict[str, str] = field(default_factory=dict)
    answers: dict[str, tuple[ThreadAnswer, str | None]] = field(default_factory=dict)
    prompts: dict[str, str] = field(default_factory=dict)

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

    def capabilities(self) -> Capabilities:
        self.running()
        board = Switches(board=Switch(on=self.board_on))
        return Capabilities(text="Board", capabilities=board)

    def send(self, message: Message) -> Sent:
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
        earlier = [sent for sent, one in self.messages if one.thread == message.thread]
        message_id = f"msg_{len(self.messages) + len(self.posts) + 1}"
        thread_id = earlier[0].thread_id if earlier else message_id
        asked = tuple(
            plannotator_inbox.Asked(key=f"q-{number}", prompt=found["prompt"].strip())
            for number, found in enumerate(OPENER.finditer(message.body), start=1)
        )
        for named in message.supersedes:
            self.withdrawn(named)
        sent = Sent(
            message_id=message_id,
            thread_id=thread_id,
            new_thread=not earlier,
            url=f"{INBOX}/t/{thread_id}",
            questions=asked,
            replayed=False,
        )
        for one in asked:
            self.states[f"{message_id}/{one.key}"] = "open"
            self.prompts[f"{message_id}/{one.key}"] = one.prompt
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
            attachments=tuple(
                plannotator_threads.Attachment(path=one) for one in message.attachments
            ),
        )
        self.messages.append((sent, message))
        self.posts.append((thread_id, shown))
        return sent

    def withdrawn(self, named: str) -> None:
        for name in [
            one for one in self.states if one == named or one.startswith(f"{named}/")
        ]:
            if self.states[name] in {"open", "picked"}:
                self.states[name] = "superseded"

    def owner_answers(
        self, thread_id: str, answers: dict[str, ThreadAnswer], body: str
    ) -> str:
        """The owner's reply that sends his answers, each named `MESSAGE/KEY`: its id. A
        question that no longer waits keeps its state, as the Inbox lets no answer of it
        go."""
        reply_id = self.owner_reply(thread_id, body)
        for name, answer in answers.items():
            if self.states.get(name) in {"open", "picked"}:
                self.states[name] = "sent"
                self.answers[name] = (answer, reply_id)
        return reply_id

    def owner_picks(self, name: str, answer: ThreadAnswer) -> None:
        """The owner's pick on the question `MESSAGE/KEY`, which he has not sent yet."""
        self.states[name] = "picked"
        self.answers[name] = (answer, None)

    def owner_reply(
        self, thread_id: str, body: str, reply_to: str | None = None
    ) -> str:
        """The owner's reply in the thread: its id."""
        reply_id = f"msg_{len(self.messages) + len(self.posts) + 1}"
        said = ThreadMessage(
            id=reply_id, author=Author(kind="person"), body=body, reply_to=reply_to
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

    def carded(self) -> None:
        self.running()
        if not self.board_on:
            raise Refusal(
                "plannotator-board_off",
                "plannotator card was refused: the Board is off",
                "the owner turns the Board on in the Inbox's Settings, Capabilities",
            )

    def create(self, card: NewCard) -> Card:
        self.carded()
        made = Card(
            id=f"crd_{len(self.board) + 1}", title=card.title, column=card.column
        )
        self.board[made.id] = made
        return made

    def move(self, card_id: str, column: Column, say: str | None) -> Card:
        self.carded()
        moved = Card(id=card_id, title=self.board[card_id].title, column=column)
        self.board[card_id] = moved
        return moved

    def say(self, card_id: str, text: str) -> Card:
        self.carded()
        return self.board[card_id]

    def cards(self) -> CardList:
        self.carded()
        return CardList(cards=tuple(self.board.values()), total=len(self.board))
