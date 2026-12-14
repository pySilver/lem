"""His picks on the scan's review in Lem's home folder: a Keep on a scan's finding writes the item
in the repository that owns its cause, bound to the pair of that repository's checkout and the
proposal's name, never to the name alone; and a Keep sent while its repository does not read waits
for it, through a withdrawal of the review, and is written from `review/sent.json` alone once the
repository is on the machine's list again (`docs/plans/2026-12-14-scan-review-in-lem-home.md`,
task 4, criterion 2; decisions 2 and 3).

The findings are written by the app's own add and verdict in each repository, as the scan files a
proposal (`scan/filing.filed_in` calls `adding.added`) and the judge passes it. The home review is
written as `lem scan tell` leaves it: its message on the fake Inbox in the thread
`proposals-scan-review`, and its entry in `review/sent.json` of Lem's home folder, each question
with its finding's name and its checkout's path (`review_sent.Asking.checkout`, task 1). His picks
are read by the home read of task 4, `lem.addons.scan.picks.taken(threads, home, today)`, which
`lem scan review`, `lem scan tell` and the board's home look call; it gives what it saved as
`review_picks.taken` does.
"""

import datetime as dt
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import msgspec

from lem.addons.proposals import (
    adding,
    heads,
    review_findings,
    review_sent,
    verdicting,
    verdicts,
)
from lem.addons.proposals.given import Given, RunGiven
from lem.addons.scan import picks
from lem.board import workspaces
from lem.ports.plannotator_inbox import Message
from lem.ports.plannotator_threads import ThreadAnswer
from lem.store import places, reviewer_items
from unit.scan.world import Mac

if TYPE_CHECKING:
    from pathlib import Path

    from fakes.plannotator import FakePlannotator
    from lem.ports.plannotator_inbox import Sent
    from lem.ports.plannotator_threads import Thread

DAY = dt.date(2026, 12, 14)
TUE = dt.date(2026, 12, 15)
WED = dt.date(2026, 12, 16)
SCANNED = dt.datetime(2026, 12, 14, 3, 0, tzinfo=dt.UTC)
# The name the scan's first proposal of the day gets in each repository.
NAME = "scan of 2026-12-14 #1"
# The home review's thread in the Inbox project of Lem's home folder.
THREAD = "proposals-scan-review"
KEEP = ThreadAnswer(selected=("Keep",))


@dataclass
class Reads:
    """The owner's Inbox as a read of his picks sees it, with the id of each thread it read."""

    inbox: FakePlannotator
    threads: list[str] = field(default_factory=list)

    def thread(self, thread_id: str) -> Thread:
        self.threads.append(thread_id)
        return self.inbox.thread(thread_id)


def filed(checkout: Path, cause: str) -> str:
    """The scan's proposal of `cause`, filed in `checkout` on `DAY` and passed by the judge;
    its name."""
    state = places.state_of(checkout)
    given = Given(
        area="checks",
        move=f"Fix: {cause}",
        body=f"A builder of each task: {cause}.",
        source="The scan of 2026-12-14 03:00.",
        where="AGENTS.md",
    )
    run = RunGiven(read="narrow searches of each transcript", proposals=(given,))
    (name,) = adding.added(state, "scan", DAY, run, SCANNED).names
    passed = verdicts.VerdictGiven(
        proposal=name, passed="checks", harm=4, why=f"{cause} costs a run"
    )
    verdicting.judged(state, verdicts.VerdictsGiven(verdicts=(passed,)), DAY)
    return name


def block(name: str, checkout: Path) -> str:
    """The question block of the home review on the finding `name` of `checkout`."""
    label = f"{name} in {checkout.name}"
    prompt = f"The review of {DAY.isoformat()}: keep or drop {label}?"
    return f":::question\n{prompt}\n- Keep\n- Drop\n:::\n"


def reviewed(mac: Mac, asked: tuple[tuple[str, Path], ...]) -> Sent:
    """The home review of `DAY` that asks each finding of `asked`, by its name and its
    checkout, as the Inbox took it and `review/sent.json` of Lem's home folder holds it; the
    Inbox's receipt."""
    made = review_sent.read(mac.home).folder_id
    key = review_sent.key_of(mac.home, made, 1)
    body = "".join(block(name, checkout) for name, checkout in asked)
    subject = f"The scan's review of {DAY.isoformat()}"
    message = Message(thread=THREAD, body=body, subject=subject, idempotency_key=key)
    receipt = mac.inbox.send(message)
    questions = zip(asked, receipt.questions, strict=True)
    entry = {
        "kind": "review",
        "number": 1,
        "key": key,
        "state": "sent",
        "day": DAY,
        "findings": [
            {"finding": name, "key": one.key, "checkout": str(checkout)}
            for (name, checkout), one in questions
        ],
        "subject": subject,
        "body": body,
        "message": receipt.message_id,
        "thread": receipt.thread_id,
        "link": receipt.url,
    }
    entries = msgspec.convert(
        {"entries": [entry], "folder_id": made}, review_sent.Entries
    )
    review_sent.write(mac.home, entries)
    return receipt


def withdrawn(mac: Mac, review: Sent) -> None:
    """The withdrawal of the home review `review` on `TUE`, as the Inbox took it and
    `review/sent.json` of Lem's home folder holds it."""
    entries = review_sent.read(mac.home)
    key = review_sent.key_of(mac.home, entries.folder_id, 2)
    body = "No scan finding is open; the questions of the review wait for no answer."
    message = Message(
        thread=THREAD,
        body=body,
        reply_to=review.message_id,
        supersedes=(review.message_id,),
        idempotency_key=key,
    )
    receipt = mac.inbox.send(message)
    ended = msgspec.structs.replace(entries.of(1), state="withdrawn")
    withdrawal = review_sent.Entry(
        kind="withdraw",
        number=2,
        key=key,
        state="sent",
        day=TUE,
        body=body,
        reply_to=review.message_id,
        supersedes=(review.message_id,),
        message=receipt.message_id,
        thread=receipt.thread_id,
        link=receipt.url,
    )
    review_sent.write(mac.home, entries.put(ended).put(withdrawal))


def backlog(checkout: Path) -> list[Path]:
    """The files of the reviewer's backlog folder of `checkout`."""
    return sorted((checkout / places.STATE / reviewer_items.BACKLOG).glob("*.md"))


def state_of(checkout: Path, name: str) -> str:
    """The review state of the finding `name` of `checkout`."""
    found = review_findings.read(checkout / places.STATE).of(name)
    assert found is not None
    return found.state


def test_a_keep_on_shops_question_writes_one_item_in_shop_and_none_in_blog(
    tmp_path: Path,
) -> None:
    mac = Mac(tmp_path)
    shop = mac.checkout("shop")
    blog = mac.checkout("blog")
    in_shop = filed(shop, "the checks ran from the main checkout")
    in_blog = filed(blog, "the docs build skipped the plans")
    # Two findings with one name: the name counts from 1 in each repository.
    assert in_shop == in_blog == NAME
    review = reviewed(mac, ((NAME, shop), (NAME, blog)))
    shops, _ = (f"{review.message_id}/{one.key}" for one in review.questions)
    mac.inbox.owner_answers(review.thread_id, {shops: KEEP}, "Q1 Keep")

    done = picks.taken(Reads(mac.inbox), mac.home, DAY)

    assert [one.pick for one in done.picks] == ["keep"]
    assert done.not_taken == ()
    (item,) = backlog(shop)
    assert heads.read(item).proposals == (NAME,)
    assert backlog(blog) == []
    assert state_of(shop, NAME) == "kept"
    assert state_of(blog, NAME) == "open"
    written = item.read_bytes()

    again = picks.taken(Reads(mac.inbox), mac.home, TUE)

    assert (again.picks, again.not_taken) == ((), ())
    assert backlog(shop) == [item]
    assert item.read_bytes() == written
    assert backlog(blog) == []
    assert state_of(blog, NAME) == "open"


def test_a_keep_sent_while_shop_is_away_waits_through_the_withdrawal_for_shop(
    tmp_path: Path,
) -> None:
    mac = Mac(tmp_path)
    shop = mac.checkout("shop")
    filed(shop, "the checks ran from the main checkout")
    review = reviewed(mac, ((NAME, shop),))
    # Shop's folder goes away, and the board server takes it off the list.
    away = tmp_path / "away" / "shop"
    away.parent.mkdir()
    shop.rename(away)
    workspaces.changed(mac.home, str(shop), add=False)
    (asked,) = review.questions
    mac.inbox.owner_answers(
        review.thread_id, {f"{review.message_id}/{asked.key}": KEEP}, "Q1 Keep"
    )
    withdrawn(mac, review)

    waits = picks.taken(Reads(mac.inbox), mac.home, TUE)

    assert waits.picks == ()
    assert not shop.exists()
    assert backlog(away) == []
    assert state_of(away, NAME) == "open"
    assert review_sent.read(mac.home).of(1).closed
    # Shop comes back, and the next `lem` command in it puts it on the list again.
    away.rename(shop)
    workspaces.changed(mac.home, str(shop), add=True)
    sends = len(mac.inbox.sends)
    reads = Reads(mac.inbox)

    done = picks.taken(reads, mac.home, WED)

    assert reads.threads == []
    assert [one.pick for one in done.picks] == ["keep"]
    (item,) = backlog(shop)
    assert heads.read(item).proposals == (NAME,)
    assert state_of(shop, NAME) == "kept"
    assert len(mac.inbox.sends) == sends
