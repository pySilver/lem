"""The moved ask: the open questions of a talk carried to the task's thread in the owner's Inbox
while he is away from the Mac, one message for each task, kept on record before its send, and
settled by its receipt (task 2 of `docs/plans/2026-12-10-away-from-the-mac-moves-the-talk.md`,
criteria 1, 3, 4 and 5, and case b of question 1 of its plan talk).

The Mac's idle time and the board server's pass are other tasks': a case here freezes, sends and
receives a task's moved ask with the functions the pass calls (`app/asks/moving.py`), against the
fake Inbox."""

import json
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.plannotator import FakePlannotator
from lem.app.asks import moving, send, took_typed
from lem.app.asks.took_out import Typed
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.asks import made
from lem.ports.plannotator_pages import Annotated
from lem.records.asks import Ask
from lem.store import places
from unit.asks import pages, world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator_inbox import Sent

FORM = "Which export form, A or B?"
# The second question of a talk's page; tests/unit/owner/test_owner_word_decisions_proof.py
# imports it.
CELL = "Keep the empty cell? (y/n)"
PICKED_A = Annotated(
    feedback=world.feedback(world.answer(1, FORM, "Answer: A (your recommendation)"))
)


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    """The task in its interview, a talk: its asks wait in the session."""
    found = world.workspace(tmp_path / "shop")
    world.task(found)
    return found


@pytest.fixture
def fake() -> FakePlannotator:
    """The owner's Inbox on this Mac."""
    return FakePlannotator(session=world.SESSION)


def where(checkout: Path) -> tuple[Path, str]:
    """The task's state folder and its slug."""
    return checkout / places.STATE, world.SLUG


def asked(checkout: Path, fake: FakePlannotator, tmp_path: Path, text: str) -> Ask:
    """An ask of the talk that waits in the session: a line the session put, or a talk's page
    as Lem 0.4.27 put it (`world.session_page`)."""
    path = world.ask_file(tmp_path / "session", text, f"ask-{len(fake.pages)}.md")
    if world.is_page(path):
        return world.session_page(checkout, path)
    world.put_ask(checkout, fake, path)
    ask = world.ask_of(checkout)
    assert ask.place == "session"
    return ask


def moved_now(checkout: Path, fake: FakePlannotator) -> Ask:
    """The task's moved ask, frozen, sent as the server and received now."""
    done = moving.sent(fake, where(checkout), clock.now())
    assert done is not None
    return now_of(checkout, done.id)


def now_of(checkout: Path, ask_id: str) -> Ask:
    """The ask `ask_id` as the task's record holds it now."""
    return next(one for one in world.read(checkout).task.asks if one.id == ask_id)


def sent_of(fake: FakePlannotator) -> list[tuple[Sent, str]]:
    """Each message of the fake Inbox that asks questions, with its body."""
    return [(sent, message.body) for sent, message in fake.messages if sent.questions]


def typed(checkout: Path, fake: FakePlannotator, question: str, words: str) -> object:
    """His words typed in the session as the answer to `question` (`ASK/N`)."""
    given = Typed(question=question, words=words)
    return took_typed.took(checkout, world.SLUG, given, fake)


# Criteria 1, 3 and 4.
def test_a_move_puts_the_open_questions_of_the_page_in_one_message_and_closes_the_page(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path, world.INTERVIEW_ASK)
    world.opened(checkout, ask)
    moved = moved_now(checkout, fake)
    ((sent, body),) = sent_of(fake)
    assert len(sent.questions) == 3
    assert moved.moved_from == (f"{ask.id}/1", f"{ask.id}/2", f"{ask.id}/3")
    assert [one.key for one in moved.questions] == ["q-1", "q-2", "q-3"]
    assert (moved.place, moved.receipt is not None) == ("inbox", True)
    assert body.startswith(f"# The questions of {world.SLUG}\n")
    assert "## The export of notes in order" in body
    # The explainer of the page goes with the message.
    assert moved.attachments == ("explainer/question-1.html",)
    assert "\nExplainer: `" in body
    # One place: the questions leave the session, and the page over it is stopped.
    carried = now_of(checkout, ask.id)
    assert [one.state for one in carried.questions] == ["withdrawn"] * 3
    assert carried.pages[0].ended == "stopped"
    assert [due.effect for due in carried.due] == ["stop"]


# Criterion 5: an answer typed in the session while the send is under way is taken once, and
# its question leaves the Inbox at the receipt.
def test_an_answer_typed_between_the_freeze_and_the_receipt_withdraws_its_inbox_question(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path, world.TWO_ASK)
    frozen = moving.frozen(where(checkout), clock.now())
    assert frozen is not None
    assert frozen.receipt is None
    typed(checkout, fake, f"{ask.id}/2", "No")
    send.sent(fake, where(checkout), frozen, made.SERVER, clock.now())
    moved = now_of(checkout, frozen.id)
    message = moved.receipt.message_id if moved.receipt else ""
    assert moved.questions[1].state == "answered"
    assert moved.questions[1].answer is not None
    assert moved.questions[1].answer.source == "typed"
    assert fake.states[f"{message}/q-2"] == "superseded"
    assert fake.states[f"{message}/q-1"] == "open"
    carried = now_of(checkout, ask.id)
    assert [one.state for one in carried.questions] == ["withdrawn", "answered"]


# Criterion 5: after the move, words typed for a question of the session go to the moved one.
def test_words_typed_for_a_moved_question_are_refused_with_the_key_that_carries_it(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake, tmp_path, world.TWO_ASK)
    moved = moved_now(checkout, fake)
    with pytest.raises(Refusal) as refused:
        typed(checkout, fake, f"{ask.id}/1", "A")
    assert refused.value.code == "ask-moved"
    assert f"--question {moved.id}/1" in refused.value.fix


# Case b: the page printed his decision before the receipt's write stopped it.
def test_a_page_decision_printed_before_the_move_is_taken_on_the_moved_question(
    checkout: Path, tmp_path: Path
) -> None:
    fake = pages.pages()
    tree = pages.tree()
    mac = pages.mac_of(fake, tree, tmp_path)
    ask = asked(checkout, fake, tmp_path, world.TWO_ASK)
    fake.rounds = 1
    fake.annotate_ends["page"] = PICKED_A
    tree.then = lambda: moving.sent(fake, where(checkout), clock.now())
    pages.shown(checkout, ask.id, mac)
    (moved,) = [one for one in world.read(checkout).task.asks if one.moved_from]
    answer = moved.questions[0].answer
    assert answer is not None
    assert (answer.source, answer.words) == ("page", "A")
    assert moved.questions[1].state == "open"
    message = moved.receipt.message_id if moved.receipt else ""
    assert fake.states[f"{message}/q-1"] == "superseded"


# Two releases: a record of the old form reads, and keeps each of its keys.
def test_an_ask_of_the_release_before_reads_and_keeps_its_keys() -> None:
    old = msgspec.json.decode(json.dumps(world.OLD_ASK).encode(), type=Ask)
    assert old.moved_from == ()
    written = json.loads(msgspec.json.encode(old))
    assert world.keys_of(world.OLD_ASK) <= world.keys_of(written)
    assert "moved_from" not in written
