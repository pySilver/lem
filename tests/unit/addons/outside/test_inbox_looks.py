"""The owner's look at a merge page, written at the Inbox's receipt of his merge question
(`docs/plans/2026-12-09-second-look-opens-with-what-changed.md`): the look keeps a copy of the
page he got, which a later round that makes the page of the same tip again leaves as it was
(criterion 3); a question whose reply the Inbox lost writes no look, so a page he never got is
no last look, and the receipt of its retry under the same key writes it, with the base of the
proposal of its tip (criterion 4).

Each look is read from its files, `explainer/looks/AT/look.json` beside its copy of the page,
`explainer.html`; each moment comes from the kernel's clock, as the other Inbox cases take
theirs."""

from dataclasses import dataclass, field
from datetime import timedelta
from typing import TYPE_CHECKING

import httpx
import msgspec

from lem.addons.inbox import client, prepare, source
from lem.addons.inbox.delivery import Delivery
from lem.addons.inbox.messages import Sent
from lem.addons.inbox.records import Record
from lem.kernel.errors import Refusal
from lem.model.landing import explainer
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


def question(tmp_path: Path) -> tuple[Here, Entry]:
    """The task's record on disk, its page of `TIP` made, and the entry of its merge message:
    a question its session answers."""
    found = facts_of(look_of(called()))
    here = here_of(tmp_path, found.look.record)
    tasks.create(here.where.state, found.look.record)
    made(here, found.row.task)
    wait = source.wait_of(found)
    assert wait is not None
    return here, prepare.prepare(here, BOARD, (found,), wait)


def looks(here: Here, entry: Entry) -> list[tuple[str, str]]:
    """The tip and the base of each look on record in the task's folder,
    `explainer/looks/AT/look.json`, in the order of their moments."""
    folder = here.folder(entry.wait.task) / explainer.FOLDER / "looks"
    kept = (
        msgspec.json.decode(one.read_bytes())
        for one in sorted(folder.glob("*/look.json"))
    )
    return [(one["tip"], one["base"]) for one in kept]


def test_criterion_4_the_receipt_of_a_retry_writes_the_look_a_lost_reply_did_not(
    tmp_path: Path,
) -> None:
    here, entry = question(tmp_path)
    replies = Replies(lost=True)
    delivery = delivery_of(here, replies, entry)
    delivery.new(entry.wait)
    assert looks(here, entry) == []
    replies.lost = False
    (pending,) = delivery.saved.entries
    delivery.send(pending)
    assert looks(here, entry) == [(TIP, BASE)]


def test_criterion_3_his_look_keeps_the_page_he_got_when_a_later_round_makes_it_again(
    tmp_path: Path,
) -> None:
    here, entry = question(tmp_path)
    delivery_of(here, Replies(), entry).new(entry.wait)
    folder = here.folder(entry.wait.task) / explainer.FOLDER
    page = folder / TIP / explainer.PAGE
    got = page.read_text(encoding="utf-8")
    page.write_text("<html>a later round of the same tip</html>", encoding="utf-8")
    copies = sorted((folder / "looks").glob(f"*/{explainer.PAGE}"))
    assert [one.read_text(encoding="utf-8") for one in copies] == [got]
    assert looks(here, entry) == [(TIP, BASE)]
