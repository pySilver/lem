"""The read of the owner's picks from a repository's review thread: one reply that answers several
questions saves each pick once, for the finding its question's `MESSAGE/KEY` names; a pick on a
review that a newer one replaced counts for its own finding and for no other; and no answer writes
nothing (`docs/plans/2026-12-13-review-picks-keep-or-drop.md`, tasks 3 and 4, criteria 1, 2 and
5).

The records and the reviews are written by the app's own add, verdict, review and tell on the fake
Inbox, as part 1's case writes them (`test_repository_review.py`); the owner answers in the fake's
review thread. His picks are read where Lem reads them: criterion 1's first read is `lem proposals
review` before its choice (`review_due.reviewed` with the Inbox), criterion 2's is the tell after
its send, and each later read is `review_picks.taken`, as the board's look calls it. The last case
checks the fake itself: a question that a `Replaces:` line names takes no later answer, as in the
Inbox, which criterion 2's case rests on (task 1).
"""

import datetime as dt
import logging
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.plannotator import FakePlannotator
from lem.addons.inbox import notes
from lem.addons.proposals import (
    heads,
    listing,
    review_due,
    review_findings,
    review_picks,
    review_sent,
    telling,
    told_files,
)
from lem.addons.proposals.listed import DroppedOne
from lem.addons.proposals.told_record import ToldRecord
from lem.kernel.errors import Refusal
from lem.ports.plannotator_inbox import Message
from lem.ports.plannotator_threads import ThreadAnswer
from lem.store import places
from unit.addons.flow.test_repository_review import MON, TUE, WED, Lem, at, monday

if TYPE_CHECKING:
    from pathlib import Path

KEEP = ThreadAnswer(selected=("Keep",))
DROP = ThreadAnswer(selected=("Drop",))
# The finding of criterion 2.
TWO_MESSAGES = "The retro sends two messages for one run"


def questions(lem: Lem, number: int) -> list[tuple[str, str]]:
    """The finding and the `MESSAGE/KEY` of each question of the review `number`, in their
    order."""
    entry = review_sent.read(lem.state).of(number)
    assert entry.message is not None
    return [(one.finding, f"{entry.message}/{one.key}") for one in entry.findings]


def thread_of(lem: Lem) -> str:
    """The review thread's id in the Inbox."""
    (thread,) = {one.thread for one in review_sent.read(lem.state).entries} - {None}
    assert thread is not None
    return thread


def told_after(lem: Lem, day: dt.date, due: review_due.Reviewed) -> telling.Telling:
    """`lem proposals tell` of the retro on `day` after the review `due` that `lem proposals
    review` chose, with the explainer page of the findings it asks."""
    names = "".join(f"<li>{one.name}</li>" for one in due.findings)
    page = lem.pages / f"page-{day.isoformat()}.html"
    page.write_text(f"<html><body><ul>{names}</ul></body></html>", "utf-8")
    return telling.told(lem.inbox, lem.checkout, lem.state, at(day, 7), str(page))


def states(lem: Lem) -> dict[str, str]:
    """The review state of each finding, by its name."""
    return {one.name: one.state for one in review_findings.read(lem.state).findings}


def backlog(lem: Lem) -> list[Path]:
    """The files of the backlog folder of the checkout, where his Keep writes its item."""
    return sorted((lem.checkout / "docs/backlog").glob("*.md"))


def dropped(lem: Lem) -> list[str]:
    """The name of each proposal the day records give as dropped."""
    drops = listing.listed(lem.state).dropped
    assert all(isinstance(one, DroppedOne) for one in drops)
    return [one.name for one in drops]


def test_one_reply_saves_keep_on_question_1_and_drop_on_question_3_once(
    tmp_path: Path,
) -> None:
    lem = Lem(tmp_path)
    first, second, third, fourth = monday(lem)
    asked = questions(lem, 1)
    assert [name for name, _ in asked] == [first, second, third, fourth]
    lem.inbox.owner_answers(
        thread_of(lem), {asked[0][1]: KEEP, asked[2][1]: DROP}, "Q1 Keep, Q3 Drop"
    )

    # Tuesday's `lem proposals review` reads his picks before it chooses.
    due = review_due.reviewed(lem.state, lem.checkout, TUE, inbox=lem.inbox)

    assert {(one.finding, one.pick) for one in due.picks} == {
        (first, "keep"),
        (third, "drop"),
    }
    assert due.not_taken == ()
    assert [one.name for one in due.findings] == [second, fourth]
    assert states(lem) == {
        first: "kept",
        second: "open",
        third: "dropped",
        fourth: "open",
    }
    (item,) = backlog(lem)
    assert dropped(lem) == [third]
    written = item.read_bytes()

    again = review_picks.taken(lem.inbox, lem.state, WED)

    assert (again.picks, again.not_taken) == ((), ())
    assert backlog(lem) == [item]
    assert item.read_bytes() == written
    assert dropped(lem) == [third]
    assert states(lem)[first] == "kept"


def test_a_pick_on_a_replaced_review_counts_for_its_own_finding_and_no_other(
    tmp_path: Path,
) -> None:
    lem = Lem(tmp_path)
    found = lem.ran(
        "retro", MON, ("Wait for the port", TWO_MESSAGES, "Time the fetch", "Name it")
    )
    lem.judged(MON, dict(zip(found, (4, 3, 2, 1), strict=True)))
    assert lem.told(MON).went == "review"
    monday_asked = questions(lem, 1)
    two_messages, monday_key = monday_asked[1]
    assert two_messages == found[1]
    tuesday_found = lem.ran("night", TUE, ("Pin the port", "Cache the fetch"))
    lem.judged(TUE, dict.fromkeys(tuesday_found, 5))
    due = lem.reviewed(TUE)
    # His reply to Monday's message picks Keep on its question 2, after Tuesday's choice and
    # before Tuesday's send replaces Monday's questions.
    lem.inbox.owner_answers(thread_of(lem), {monday_key: KEEP}, "Q2 Keep")
    # Tuesday's tell reads his picks once, after its send.
    told = told_after(lem, TUE, due)

    assert told.went == "review"
    assert [(one.finding, one.pick) for one in told.picks] == [(two_messages, "keep")]
    tuesday_asked = questions(lem, 2)
    assert tuesday_asked[3][0] == two_messages
    assert monday_asked[3][0] != two_messages
    every = set(found) | set(tuesday_found)
    assert states(lem) == {
        name: "kept" if name == two_messages else "open" for name in every
    }
    (item,) = backlog(lem)

    # His Drop on Tuesday's copy of that finding, sent later, takes no second decision.
    lem.inbox.owner_answers(thread_of(lem), {tuesday_asked[3][1]: DROP}, "Q4 Drop")

    later = review_picks.taken(lem.inbox, lem.state, WED)

    assert later.picks == ()
    assert [one.finding for one in later.not_taken] == [two_messages]
    assert all(one.why for one in later.not_taken)
    assert states(lem)[two_messages] == "kept"
    assert backlog(lem) == [item]
    assert dropped(lem) == []


def test_with_no_answer_two_days_of_reads_write_nothing(tmp_path: Path) -> None:
    lem = Lem(tmp_path)
    found = lem.ran("night", MON, ("Pin the port", "Cache the fetch", "Split the log"))
    lem.judged(MON, dict(zip(found, (3, 2, 1), strict=True)))
    assert lem.told(MON).went == "review"
    # A Keep he picked and never sent is no answer.
    (_, first_key), *_ = questions(lem, 1)
    lem.inbox.owner_picks(first_key, KEEP)

    reads = [review_picks.taken(lem.inbox, lem.state, day) for day in (MON, TUE, WED)]

    assert [(one.picks, one.not_taken) for one in reads] == [((), ())] * 3
    assert backlog(lem) == []
    assert states(lem) == dict.fromkeys(found, "open")
    assert dropped(lem) == []


def item_text(added: str, title: str) -> str:
    """An item a person wrote into the backlog folder, added on `added`."""
    return (
        f"---\nworth: later\nwhere: tests/serve.py\nadded: {added}\n---\n"
        f"# {title}\n\nThe run waits for the port.\n"
    )


def told_before(lem: Lem) -> None:
    """The receipt of a told send in a thread of its own, as a release before the review sent
    one: while one is there, each look reads the head of every item of the backlog folder
    (`notes_open.opened`)."""
    night = dt.date(2026, 12, 7)
    stem = told_files.Stem(kind="night", day=night, send=1)
    receipt = ToldRecord(
        kind="night",
        date=night,
        send=1,
        path=f"{stem.text}.md",
        proposals=(1,),
        thread=f"proposals-{stem.text}",
        idempotency_key=stem.text,
        message_id="msg_1",
        thread_id="thread_1",
        url="http://localhost:19432/thread_1",
        at=at(night, 7),
    )
    folder = lem.state / told_files.FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{stem.text}.json").write_bytes(msgspec.json.encode(receipt))


def test_an_item_that_does_not_read_stops_no_look_and_the_log_names_it(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    lem = Lem(tmp_path)
    monday(lem)
    (finding, key), *_ = questions(lem, 1)
    lem.inbox.owner_answers(thread_of(lem), {key: KEEP}, "Q1 Keep")
    folder = lem.checkout / "docs/backlog"
    folder.mkdir(parents=True, exist_ok=True)
    good = folder / "the-port-waits.md"
    good.write_text(item_text("2026-12-01", "The port waits"), "utf-8")
    # A day that February 2026 does not have, which YAML reads as a ValueError.
    no_day = folder / "a-day-february-has-not.md"
    no_day.write_text(item_text("2026-02-30", "A day February has not"), "utf-8")
    # Latin-1 bytes, which are not UTF-8.
    latin = folder / "the-cafe-waits.md"
    latin.write_bytes(item_text("2026-12-01", "The caf\u00e9 waits").encode("latin-1"))
    told_before(lem)
    before = {path: path.read_bytes() for path in backlog(lem)}

    # The look takes the owner's notes after the move of the kept items, then his picks
    # (`workspace.tick`).
    with caplog.at_level(logging.WARNING):
        problem = notes.step(places.workspace(lem.checkout), TUE)
    taken = review_picks.taken(lem.inbox, lem.state, TUE)

    assert problem is None
    assert [(one.finding, one.pick) for one in taken.picks] == [(finding, "keep")]
    assert states(lem)[finding] == "kept"
    (kept,) = set(backlog(lem)) - set(before)
    assert heads.read(kept).proposals == (finding,)
    assert {path: path.read_bytes() for path in before} == before
    assert str(no_day) in caplog.text
    assert str(latin) in caplog.text
    assert str(good) not in caplog.text


def block(prompt: str, replaces: str = "") -> str:
    """A question block of a review, Keep or Drop, with the line of the ids it replaces."""
    line = f"\nReplaces: {replaces}" if replaces else ""
    return f":::question\n{prompt}{line}\n- Keep\n- Drop\n:::\n"


def test_the_fake_inbox_lets_no_answer_go_on_a_question_a_replaces_line_names() -> None:
    fake = FakePlannotator()
    first = fake.send(
        Message(thread="review", body=block("Wait?") + block("Retry?") + block("Time?"))
    )
    opened, picked, sent = (f"{first.message_id}/{one.key}" for one in first.questions)
    fake.owner_picks(picked, KEEP)
    fake.owner_answers(first.thread_id, {sent: DROP}, "Q3 Drop")

    fake.send(
        Message(thread="review", body=block("Wait?", f"{opened}, {picked}, {sent}"))
    )

    states = {name: fake.states[name] for name in (opened, picked, sent)}
    assert states == {opened: "superseded", picked: "superseded", sent: "sent"}
    fake.owner_answers(first.thread_id, {opened: KEEP, picked: KEEP}, "Q1 Q2 Keep")
    assert (fake.states[opened], fake.states[picked]) == ("superseded", "superseded")
    assert opened not in fake.answers
    assert fake.answers[picked][1] is None
    messages = len(fake.messages)

    with pytest.raises(Refusal) as refused:
        fake.send(Message(thread="review", body=block("Name?", "msg_99/q-1")))

    assert refused.value.code == "plannotator-invalid_supersedes"
    assert len(fake.messages) == messages
