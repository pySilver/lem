"""The owner's look at a merge page, written at the Inbox's receipt of his merge question
(criteria 3 and 4 of `docs/plans/2026-12-09-second-look-opens-with-what-changed.md`): a question
that a session answers and that attaches the page writes the look once, with the base of the
proposal of its tip and a copy of the page; the receipt of a retry under the same key writes it
too; a lost reply, a message that went without the page and a proposal of another tip write
none.

Each moment comes from the kernel's clock, as the other Inbox cases take theirs."""

from dataclasses import dataclass, field
from datetime import timedelta
from typing import TYPE_CHECKING

import httpx
from msgspec.structs import replace

from lem.addons.inbox import client, prepare, source
from lem.addons.inbox.delivery import Delivery
from lem.addons.inbox.messages import Sent
from lem.addons.inbox.records import Record
from lem.app.landing import explainer_looks
from lem.kernel.errors import Refusal
from lem.model.landing import explainer
from lem.records.landing.explainer import Look
from lem.store import tasks
from unit.addons.outside.test_inbox_explainer import (
    BOARD,
    OPEN,
    called,
    facts_of,
    here_of,
    look_of,
    made,
)
from unit.landing.worlds import BASE, TIP

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.inbox.messages import Payload
    from lem.addons.inbox.records import Entry
    from lem.app.sessions.here import Here
    from lem.records.record import Record as TaskRecord

LOST = "the Inbox's reply was lost"


@dataclass
class Replies:
    """What the owner's Inbox does with a message: it takes it and gives its receipt, or loses
    its reply while `lost` holds."""

    lost: bool = False
    taken: list[Payload] = field(default_factory=list)


@dataclass(frozen=True, slots=True, kw_only=True)
class Inbox(client.Inbox):
    """The owner's Inbox, which answers each send as `replies` says, with no call over the
    network."""

    replies: Replies

    def send(self, payload: Payload, session: str | None) -> Sent:
        """Take `payload`, or refuse it as a lost reply."""
        if self.replies.lost:
            raise Refusal("inbox-unanswered", LOST, "the next look tries again")
        self.replies.taken.append(payload)
        return Sent(message_id=f"m{len(self.replies.taken)}")


def delivery_of(here: Here, replies: Replies, entry: Entry) -> Delivery:
    """The board server's delivery of the workspace `here`, whose prepare gives `entry`."""
    inbox = Inbox(
        opened=OPEN,
        cwd=here.where.checkout,
        http=httpx.Client(transport=httpx.MockTransport(unused)),
        until=float("inf"),
        replies=replies,
    )
    return Delivery(
        state=here.where.state,
        now=entry.wait.since + timedelta(minutes=1),
        service=inbox,
        wake=lambda _: False,
        prepare=lambda _: entry,
        saved=Record(),
    )


def unused(request: httpx.Request) -> httpx.Response:
    """No case reaches the network."""
    raise AssertionError(f"a call over the network: {request.url}")


def question(
    tmp_path: Path, record: TaskRecord | None = None, *, live: bool = True
) -> tuple[Here, Entry]:
    """The task's record on disk, its page of `TIP` made, and the entry of its merge message:
    a question its session answers, or a note while no session runs (`live`)."""
    found = facts_of(look_of(record or called(), live=live), live=live)
    here = here_of(tmp_path, found.look.record)
    tasks.create(here.where.state, found.look.record)
    made(here, found.row.task)
    wait = source.wait_of(found)
    assert wait is not None
    return here, prepare.prepare(here, BOARD, (found,), wait)


def looks(here: Here, entry: Entry) -> tuple[Look, ...]:
    """The looks on record in the task's folder."""
    folder = here.folder(entry.wait.task)
    return tuple(one.look for one in explainer_looks.kept(folder))


def test_criterion_4_his_merge_question_with_the_page_writes_his_look_once(
    tmp_path: Path,
) -> None:
    here, entry = question(tmp_path)
    delivery = delivery_of(here, Replies(), entry)
    delivery.new(entry.wait)
    assert looks(here, entry) == (Look(tip=TIP, base=BASE, at=delivery.now),)
    folder = here.folder(entry.wait.task)
    (kept,) = explainer_looks.kept(folder)
    copy = explainer_looks.looks_folder(folder) / kept.name / explainer.PAGE
    assert copy.read_text(encoding="utf-8") == "<html>the page</html>"


def test_criterion_4_the_receipt_of_a_retry_writes_the_look_a_lost_reply_did_not(
    tmp_path: Path,
) -> None:
    here, entry = question(tmp_path)
    replies = Replies(lost=True)
    delivery = delivery_of(here, replies, entry)
    delivery.new(entry.wait)
    assert looks(here, entry) == ()
    replies.lost = False
    (pending,) = delivery.saved.entries
    delivery.send(pending)
    assert looks(here, entry) == (Look(tip=TIP, base=BASE, at=delivery.now),)


def test_criterion_4_a_note_with_no_session_writes_no_look(tmp_path: Path) -> None:
    here, entry = question(tmp_path, live=False)
    assert entry.wait.session is None
    delivery_of(here, Replies(), entry).new(entry.wait)
    assert looks(here, entry) == ()


def test_criterion_4_a_question_that_went_without_its_page_writes_no_look(
    tmp_path: Path,
) -> None:
    here, entry = question(tmp_path)
    assert entry.payload is not None
    bare = replace(entry, payload=replace(entry.payload, attachments=()))
    delivery_of(here, Replies(), bare).new(bare.wait)
    assert looks(here, entry) == ()


def test_criterion_4_a_proposal_of_another_tip_writes_no_look(tmp_path: Path) -> None:
    here, entry = question(tmp_path)
    slug = entry.wait.task
    record = tasks.read(here.where.state, slug)
    landing = record.landing
    assert landing is not None and landing.proposed is not None
    moved = replace(landing.proposed, tip="3" * 40)
    tasks.update(
        here.where.state,
        slug,
        lambda one: replace(one, landing=replace(landing, proposed=moved)),
        record.revision,
    )
    delivery_of(here, Replies(), entry).new(entry.wait)
    assert looks(here, entry) == ()
