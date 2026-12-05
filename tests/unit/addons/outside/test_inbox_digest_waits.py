"""The weekly digest's line on the tasks that waited on a question of the owner's after his yes
(criterion 10 and task 6 of `docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`;
decisions 5, 10 and 13 of the task): how many, the length of each wait, the task with the longest,
and how many waited past 30 minutes; a week with no such wait says so; a week with a wait and no
merge sends that line alone; each wait counts in exactly one digest, by the moment Lem learned
its end.

The machine's local time is one hour after UTC, as Warsaw's is in December, and Monday
2026-12-07 08:00 is the digest's moment, as in `test_inbox_digest.py`.
"""

import json
from datetime import UTC, datetime, timedelta, timezone
from typing import TYPE_CHECKING

import httpx
import pytest
from msgspec.structs import replace

from fakes import inbox
from fakes.records import record
from lem.addons.inbox import digest, digest_message, digest_store, waited
from lem.addons.inbox.messages import Door
from lem.addons.inbox.week import Local
from lem.records.asks import Answer, Ask, Question, Receipt, Sender
from lem.records.landing.record import Landing, Pull
from lem.store import tasks
from unit.landing.worlds import MERGED, READ
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record
    from lem.store.places import Workspace

ZONE = timezone(timedelta(hours=1))
MONDAY = datetime(2026, 12, 7, 8, 0, tzinfo=ZONE)
LAST_MONDAY = MONDAY - timedelta(days=7)
NEXT_MONDAY = MONDAY + timedelta(days=7)
TUESDAY = datetime(2026, 12, 1, 10, 0, tzinfo=ZONE)
OPEN = Door(running=True, url="http://127.0.0.1:19080")
GIFT = "gift-note-in-export"
CASE = (
    "3 tasks waited on a question of yours after your yes: 12 min, 50 min, 6 h; the "
    "longest in gift-note-in-export; 2 past 30 minutes."
)


class Inbox:
    """The owner's Inbox at its local address: each message it took."""

    def __init__(self) -> None:
        self.taken: list[dict[str, object]] = []

    def transport(self) -> httpx.MockTransport:
        return httpx.MockTransport(inbox.answering(self.answer))

    def answer(self, request: httpx.Request) -> httpx.Response:
        sent = json.loads(request.content)["params"]["arguments"]
        self.taken.append(sent)
        found = {
            "message_id": f"msg_{len(self.taken)}",
            "thread_id": "thr_1",
            "url": "/t",
        }
        return httpx.Response(
            200,
            json={"jsonrpc": "2.0", "id": 1, "result": {"structuredContent": found}},
        )


@pytest.fixture(autouse=True)
def door_open(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(digest_message.door, "status", lambda: OPEN)


def ask_of(
    reached: datetime, *ends: tuple[datetime, datetime | None], after_yes: bool = True
) -> Ask:
    """An ask that reached his Inbox at `reached`, with one question for each end: (the moment
    Lem wrote his answer, the moment the Inbox took his reply, None for an answer with no
    reply)."""
    questions = tuple(
        Question(
            number=number,
            block="question",
            prompt=f"Question {number}?",
            options=("Yes", "No"),
            key=f"q-{number}",
            state="answered",
            answer=Answer(
                words="Yes",
                picked=("Yes",),
                source="inbox",
                at=learned.astimezone(UTC),
                reply=f"msg_{number + 1}",
                sent_at=sent.astimezone(UTC) if sent else None,
            ),
        )
        for number, (learned, sent) in enumerate(ends, start=1)
    )
    receipt = Receipt(
        message_id="msg_1",
        thread_id="thr_1",
        url="/t",
        at=reached.astimezone(UTC),
        sender=Sender(by="session"),
    )
    return Ask(
        id=f"q1-{reached:%Y%m%dT%H%M%S}",
        kind="line",
        path="ask/q1/question.md",
        digest="d",
        title="A question",
        thread="t",
        idempotency_key="k",
        asked=reached.astimezone(UTC),
        questions=questions,
        receipt=receipt,
        after_yes=after_yes,
    )


def waited_on(slug: str, *asks: Ask) -> Record:
    """A task in its build whose asks are `asks`."""
    return record(slug, status="building", asks=asks)


def answered_after(slug: str, reached: datetime, length: timedelta) -> Record:
    """A task whose one question reached his Inbox at `reached` and that he answered `length`
    later, read by Lem at once."""
    end = reached + length
    return waited_on(slug, ask_of(reached, (end, end)))


def merged(slug: str, at: datetime) -> Record:
    """A task that the merge agent merged at `at`."""
    pull = Pull(number=7, url="https://github.com/o/p/pull/7", title=slug)
    done = replace(MERGED, by="merger", via="server", at=at.astimezone(UTC))
    landing = Landing(phase="ended", pull=pull, reads=(READ,), merged=done)
    return replace(
        record(slug, status="landed", since=at.astimezone(UTC)), landing=landing
    )


def last_digest(where: Workspace) -> None:
    went = digest_store.Digested(
        monday=LAST_MONDAY.date(), at=LAST_MONDAY.astimezone(UTC), message="msg_0"
    )
    digest_store.write(where.state, went)


def looked(where: Workspace, at: datetime, owners: Inbox) -> None:
    assert digest.step(where, Local(host="macbook", at=at), owners.transport()) is None


def the_case(where: Workspace) -> None:
    """Criterion 10's case: in the week before Monday 2026-12-07, three tasks wait on a
    question after his yes: 12 minutes, 50 minutes and 6 hours, the longest in
    gift-note-in-export."""
    waits = (
        ("export-notes-in-order", timedelta(minutes=12)),
        ("dates-in-the-export", timedelta(minutes=50)),
        (GIFT, timedelta(hours=6)),
    )
    for number, (slug, length) in enumerate(waits):
        tasks.create(
            where.state,
            answered_after(slug, TUESDAY + timedelta(hours=number), length),
        )


def test_criterion_10_the_digest_of_the_next_monday_says_the_line_of_the_case(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "book")
    last_digest(where)
    the_case(where)
    tasks.create(where.state, merged("long-card-values-sit-well", TUESDAY))
    owners = Inbox()
    looked(where, MONDAY, owners)
    [told] = owners.taken
    body = str(told["body"])
    assert "`long-card-values-sit-well`" in body
    assert body.endswith(f"\n\n{CASE}")
    assert told["subject"] == (
        "book on macbook: 1 task merged in the week before Monday 2026-12-07"
    )


def test_a_week_with_a_wait_and_no_merge_sends_the_digest_with_that_line_alone(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "book")
    last_digest(where)
    the_case(where)
    owners = Inbox()
    looked(where, MONDAY, owners)
    [told] = owners.taken
    assert told["body"] == CASE
    assert told["subject"] == (
        "book on macbook: no task merged in the week before Monday 2026-12-07"
    )
    saved = digest_store.read(where.state)
    assert (saved.monday, saved.message, saved.pending) == (
        MONDAY.date(),
        "msg_1",
        None,
    )


def test_a_week_with_merges_and_no_wait_past_his_yes_says_so(tmp_path: Path) -> None:
    where = workspace(tmp_path / "book")
    last_digest(where)
    tasks.create(where.state, merged("long-card-values-sit-well", TUESDAY))
    before_yes = ask_of(TUESDAY, (TUESDAY + timedelta(hours=2),) * 2, after_yes=False)
    tasks.create(where.state, waited_on("before-his-yes", before_yes))
    owners = Inbox()
    looked(where, MONDAY, owners)
    [told] = owners.taken
    assert str(told["body"]).endswith(
        "\n\nNo task waited on a question of yours after your yes."
    )


def test_a_week_with_no_merge_and_no_wait_still_sends_nothing(tmp_path: Path) -> None:
    where = workspace(tmp_path / "book")
    last_digest(where)
    open_ask = replace(
        ask_of(TUESDAY), questions=(Question(number=1, block="question", prompt="?"),)
    )
    tasks.create(where.state, waited_on("still-waits", open_ask))
    owners = Inbox()
    looked(where, MONDAY, owners)
    assert owners.taken == []
    assert digest_store.read(where.state).monday == MONDAY.date()


def test_a_wait_still_open_at_the_digest_counts_in_the_week_it_ends_and_only_there(
    tmp_path: Path,
) -> None:
    """A question reaches his Inbox on Sunday at 20:00 and waits at Monday's digest; he
    answers on Monday at 09:30. Monday 2026-12-07's digest does not name it; the next one says
    13 h 30 min, and the one after names it no more."""
    where = workspace(tmp_path / "book")
    last_digest(where)
    sunday = MONDAY - timedelta(hours=12)
    question = Question(number=1, block="question", prompt="Keep it?", key="q-1")
    waiting = replace(ask_of(sunday), questions=(question,))
    tasks.create(where.state, waited_on(GIFT, waiting))
    owners = Inbox()
    looked(where, MONDAY, owners)
    assert owners.taken == []
    end = MONDAY + timedelta(hours=1, minutes=30)
    answer = Answer(words="Yes", source="typed", at=end.astimezone(UTC))
    ended = replace(question, state="answered", answer=answer)

    def answered(before: Record) -> Record:
        ask = replace(before.task.asks[0], questions=(ended,))
        return replace(before, task=replace(before.task, asks=(ask,)))

    tasks.update(where.state, GIFT, answered, tasks.read(where.state, GIFT).revision)
    looked(where, NEXT_MONDAY, owners)
    [told] = owners.taken
    assert told["body"] == (
        "1 task waited on a question of yours after your yes: 13 h 30 min; the longest in "
        f"{GIFT}; 1 past 30 minutes."
    )
    looked(where, NEXT_MONDAY + timedelta(days=7), owners)
    assert len(owners.taken) == 1


def test_a_reply_sent_before_the_cutoff_and_read_after_it_counts_next_week_with_its_inbox_length(
    tmp_path: Path,
) -> None:
    """Decision 5 of the task: the question reached his Inbox on Monday at 07:00; his reply
    reached it at 07:20, and Lem read it at 08:10, after that Monday's digest. That digest does
    not name it; the next one says 20 min, from the Inbox's times."""
    where = workspace(tmp_path / "book")
    last_digest(where)
    reached = MONDAY - timedelta(hours=1)
    sent = reached + timedelta(minutes=20)
    read = MONDAY + timedelta(minutes=10)
    tasks.create(where.state, waited_on(GIFT, ask_of(reached, (read, sent))))
    owners = Inbox()
    looked(where, MONDAY, owners)
    assert owners.taken == []
    looked(where, NEXT_MONDAY, owners)
    [told] = owners.taken
    assert told["body"] == (
        "1 task waited on a question of yours after your yes: 20 min; the longest in "
        f"{GIFT}; none past 30 minutes."
    )


def test_a_withdrawn_question_ends_its_wait_and_the_ask_waits_until_its_last_question_ends() -> (
    None
):
    """One message of two questions reached his Inbox at 10:00: he answered the first at
    10:12, and "go alone" withdrew the second at 11:00. It is one wait of 1 hour, learned at
    11:00, not two."""
    reached = TUESDAY
    ask = ask_of(reached, (reached + timedelta(minutes=12),) * 2)
    second = Question(number=2, block="question", prompt="Keep it?", key="q-2")
    waits = replace(ask, questions=(*ask.questions, second))
    assert waited.wait_of(GIFT, waits) is None
    withdrew = (reached + timedelta(hours=1)).astimezone(UTC)
    done = replace(
        waits,
        questions=(
            ask.questions[0],
            replace(second, state="withdrawn", withdrawn=withdrew),
        ),
    )
    assert waited.wait_of(GIFT, done) == waited.Wait(
        task=GIFT, length=timedelta(hours=1), learned=withdrew
    )


def test_the_line_counts_tasks_and_lists_each_wait() -> None:
    """Two waits of one task are one task with two lengths; a wait of exactly 30 minutes is
    not past 30 minutes."""
    at = TUESDAY.astimezone(UTC)
    waits = (
        waited.Wait(task=GIFT, length=timedelta(seconds=40), learned=at),
        waited.Wait(task=GIFT, length=timedelta(minutes=30), learned=at),
        waited.Wait(task=GIFT, length=timedelta(hours=1, minutes=5), learned=at),
    )
    assert waited.line_of(waits) == (
        "1 task waited on a question of yours after your yes: under 1 min, 30 min, "
        f"1 h 5 min; the longest in {GIFT}; 1 past 30 minutes."
    )
    assert waited.line_of(()) == "No task waited on a question of yours after your yes."
