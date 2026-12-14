"""The end of a version's ask is read by its own rule (`model/asks/mockup_end.py`; criterion 5 of
`docs/plans/2026-12-14-clickable-mockup-before-the-yes.md`): his notes on the version with no
pick read as "Change it" with those notes, on the page and in an Inbox reply alike, and never as
"It is right"; a pick of "It is right" is that answer, with his notes beside it; and "Change it"
with no note is no answer, so the question still waits.

The ask is the version's of the Update task, `mockup-1.html`, with its one question and its three
options; the page's feedback holds only his note on the confirm, "name the version", as
Plannotator exports a review with no part of answers.

His bare "Change it" picked in the Inbox is no answer, which `lem ask took --inbox` tells the
session, and his notes typed in the session then complete that pick, though the Inbox holds his
sent answer, with no withdrawal owed of the question the Inbox closed at his pick (must-fix 1 of
the task's review 1). His words typed for a version that waits are read by the same rule: "change
it" alone is refused, and his free words are "Change it" with them (should 1 of its review 2)."""

from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.plannotator import FakePlannotator
from lem.app.asks import put, recorded, took_inbox, took_typed
from lem.app.asks.took_out import Typed
from lem.kernel.errors import Refusal
from lem.model.asks import mockup_end, page_end, page_read, picked
from lem.ports.plannotator_threads import ThreadAnswer
from lem.records.asks import Ask
from unit.asks import world

if TYPE_CHECKING:
    from pathlib import Path

SLUG = "board-update-button"
NOTE = "name the version"
# The ask of the version `mockup-1.html`, open, with the page it showed.
VERSION = msgspec.json.decode(
    msgspec.json.encode(
        {
            "id": "q1-20261214T200000Z",
            "kind": "page",
            "path": "ask/q1-20261214T200000Z/question.md",
            "digest": "abc",
            "title": "The mockup of the Update button",
            "thread": SLUG,
            "idempotency_key": f"lem-{SLUG}-q1-20261214T200000Z",
            "asked": "2026-12-14T20:00:00Z",
            "questions": [
                {
                    "number": 1,
                    "block": "question",
                    "prompt": "Is the mockup right?",
                    "options": list(mockup_end.OPTIONS),
                    "key": "q-1",
                }
            ],
            "pages": [
                {
                    "number": 1,
                    "keys": ["1"],
                    "pid": 4243,
                    "address": "http://localhost:61201",
                    "path": "ask/q1-20261214T200000Z/page-1/question.md",
                    "opened": "2026-12-14T20:00:02Z",
                }
            ],
            "mockup": "mockup-1.html",
        }
    ),
    type=Ask,
)
# A review's feedback with his note on the confirm of the version, and no part of answers.
NOTED = (
    f'# Annotation Feedback\n\n## Feedback on: "Install the update?"\n> {NOTE}\n\n---\n'
)


def test_his_notes_with_no_pick_read_as_change_it_and_change_it_with_no_note_is_no_answer() -> (
    None
):
    question = VERSION.questions[0]
    seen = page_read.read_page(NOTED, page_end.keys_of(VERSION, 1), VERSION)

    on_page = mockup_end.on_page(question, seen)
    in_inbox = mockup_end.read(question, None, (NOTE,), "msg_2")

    # on the page and in the Inbox, his note alone is "Change it" with that note
    assert [(one.picked, NOTE in (one.note or "")) for one in on_page.picks] == [
        ((mockup_end.CHANGE,), True)
    ]
    assert on_page.faults == ()
    assert in_inbox is not None
    assert (in_inbox.picked, in_inbox.note, in_inbox.reply) == (
        (mockup_end.CHANGE,),
        NOTE,
        "msg_2",
    )
    # "It is right" is only his pick, and keeps his notes beside it
    right = picked.Pick(number=1, picked=(mockup_end.RIGHT,), words=mockup_end.RIGHT)
    taken = mockup_end.read(question, right, (NOTE,))
    assert taken is not None
    assert (taken.picked, taken.note) == ((mockup_end.RIGHT,), NOTE)
    # "Change it" with nothing to change answers nothing: the question still waits
    bare = picked.Pick(number=1, picked=(mockup_end.CHANGE,), words=mockup_end.CHANGE)
    assert mockup_end.read(question, bare, ()) is None


# The version's ask as the session writes it (`stages/mockup.md`, step 3).
VERSION_ASK = """# Is the mockup of the Update button right?

:::question
Is the mockup right? mockup-1.html

Click it, and note on it; your notes with no pick are "Change it".

1. You click "Update to 0.4.34" on the board.
2. The confirm asks "Install the update?".

- [ ] It is right — pro: the questions start; cost: a later change of the look changes a criterion
- [ ] Change it — pro: your notes make the next version; cost: one more round before the questions
- [ ] Cancel the task — pro: nothing is built; cost: the task ends, as your drop

Recommended: It is right

Why: step 2 opens the confirm
:::
"""
# The version itself, as the session makes it.
MOCKUP = "<!DOCTYPE html><html><body><p>Mockup, not the product</p></body></html>\n"


def version_put(checkout: Path, fake: FakePlannotator) -> Ask:
    """The version `mockup-1.html` of the task in its interview, put to the owner as
    `lem ask put SLUG --file FILE --mockup mockup-1.html` puts it: in the task's Inbox thread."""
    (world.folder_of(checkout) / "mockup-1.html").write_text(MOCKUP, encoding="utf-8")
    path = world.ask_file(checkout.parent / "session", VERSION_ASK)
    asked = recorded.Asked(path=path, claude=world.SESSION, mockup="mockup-1.html")
    assert isinstance(put.put(checkout, world.SLUG, asked, fake), put.Put)
    return world.ask_of(checkout)


# Must-fix 1 of review 1: his bare "Change it" picked in the Inbox is no answer, which the take
# tells the session, and his notes typed in the session then complete it, with no withdrawal
# owed of the question the Inbox closed at his pick.
def test_a_bare_change_it_in_the_inbox_is_told_and_his_typed_notes_complete_it(
    tmp_path: Path,
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    world.task(checkout)
    fake = FakePlannotator(session=world.SESSION)
    version = version_put(checkout, fake)
    assert version.receipt is not None
    sent = f"{version.receipt.message_id}/{version.questions[0].key}"
    bare = ThreadAnswer(selected=(mockup_end.CHANGE,))
    reply = fake.owner_answers(version.receipt.thread_id, {sent: bare}, "")

    told = took_inbox.took(checkout, world.SLUG, reply, fake)

    assert told.recorded == ()
    assert len(told.unread) == 1
    assert f"--question {version.id}/1" in told.unread[0]
    typed = Typed(question=f"{version.id}/1", words=NOTE)
    took = took_typed.took(checkout, world.SLUG, typed, fake)
    answer = world.ask_of(checkout).questions[0].answer
    assert answer is not None
    assert [one.number for one in took.recorded] == [1]
    assert (answer.picked, answer.note, answer.reply) == (
        (mockup_end.CHANGE,),
        NOTE,
        reply,
    )
    assert world.ask_of(checkout).due == ()
    assert reply in world.ask_of(checkout).handled


# Should 1 of the task's review 2, a must-fix by the maintaining session's word: his words typed
# in the session for a version that waits are read by the version's rule, as his Inbox reply is:
# "change it" with no note is refused and records nothing, and his free words are "Change it" with
# that note, which withdraws the question the Inbox still holds open.
def test_his_typed_words_on_a_version_are_read_by_the_version_s_rule(
    tmp_path: Path,
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    world.task(checkout)
    fake = FakePlannotator(session=world.SESSION)
    version = version_put(checkout, fake)
    assert version.receipt is not None
    sent = f"{version.receipt.message_id}/{version.questions[0].key}"
    key = f"{version.id}/1"

    with pytest.raises(Refusal) as refused:
        took_typed.took(
            checkout, world.SLUG, Typed(question=key, words="change it"), fake
        )
    left = world.ask_of(checkout)
    took = took_typed.took(checkout, world.SLUG, Typed(question=key, words=NOTE), fake)

    assert refused.value.code == "mockup-notes"
    assert (left.questions[0].state, left.questions[0].answer) == ("open", None)
    answer = world.ask_of(checkout).questions[0].answer
    assert answer is not None
    assert [one.number for one in took.recorded] == [1]
    assert (answer.picked, answer.note) == ((mockup_end.CHANGE,), NOTE)
    assert fake.states[sent] == "superseded"


# Must-fix 1 of the landing's review 1: his note with no pick on a version in the Inbox is his first
# answer, "Change it", though the Inbox holds the question open; so his words typed in the session
# before the session took that reply are refused with the reply's id, and record nothing, and the
# take of the reply then records his note.
def test_his_typed_words_wait_for_his_earlier_note_on_the_version_in_the_inbox(
    tmp_path: Path,
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    world.task(checkout)
    fake = FakePlannotator(session=world.SESSION)
    version = version_put(checkout, fake)
    assert version.receipt is not None
    reply = fake.owner_reply(version.receipt.thread_id, NOTE)
    key = f"{version.id}/1"

    with pytest.raises(Refusal) as refused:
        took_typed.took(
            checkout, world.SLUG, Typed(question=key, words=mockup_end.RIGHT), fake
        )
    left = world.ask_of(checkout).questions[0]
    took_inbox.took(checkout, world.SLUG, reply, fake)

    assert refused.value.code == "inbox-answer-first"
    assert f"--inbox {reply}" in refused.value.fix
    assert (left.state, left.answer) == ("open", None)
    answer = world.ask_of(checkout).questions[0].answer
    assert answer is not None
    assert (answer.picked, answer.note) == ((mockup_end.CHANGE,), NOTE)


# Must-fix 2 of the landing's review 1: his typed label with a final period names that option, on a
# version that waits and after his bare "Change it" in the Inbox alike.
def test_his_typed_label_with_a_final_period_is_that_answer(tmp_path: Path) -> None:
    waits = world.workspace(tmp_path / "waits")
    world.task(waits)
    fake = FakePlannotator(session=world.SESSION)
    version = version_put(waits, fake)
    took_typed.took(
        waits,
        world.SLUG,
        Typed(question=f"{version.id}/1", words=f"{mockup_end.RIGHT}."),
        fake,
    )
    after_bare = world.workspace(tmp_path / "after-bare")
    world.task(after_bare)
    other = FakePlannotator(session=world.SESSION)
    bared = version_put(after_bare, other)
    assert bared.receipt is not None
    sent = f"{bared.receipt.message_id}/{bared.questions[0].key}"
    bare = ThreadAnswer(selected=(mockup_end.CHANGE,))
    reply = other.owner_answers(bared.receipt.thread_id, {sent: bare}, "")
    took_inbox.took(after_bare, world.SLUG, reply, other)
    took_typed.took(
        after_bare,
        world.SLUG,
        Typed(question=f"{bared.id}/1", words=f"{mockup_end.CANCEL}."),
        other,
    )

    right = world.ask_of(waits).questions[0].answer
    cancel = world.ask_of(after_bare).questions[0].answer
    assert right is not None
    assert cancel is not None
    assert (right.picked, right.note) == ((mockup_end.RIGHT,), None)
    assert (cancel.picked, cancel.note) == ((mockup_end.CANCEL,), None)


# Must-fix 1 of the landing's review 2: after his bare "Change it" in the Inbox, his note in a later
# reply is his answer "Change it" with that note; so his words typed in the session before the
# session took that reply are refused with the reply's id, and record nothing, and the take of the
# reply then records his note.
def test_after_a_bare_change_it_his_typed_words_wait_for_his_later_note_in_the_inbox(
    tmp_path: Path,
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    world.task(checkout)
    fake = FakePlannotator(session=world.SESSION)
    version = version_put(checkout, fake)
    assert version.receipt is not None
    sent = f"{version.receipt.message_id}/{version.questions[0].key}"
    bare = ThreadAnswer(selected=(mockup_end.CHANGE,))
    picked_bare = fake.owner_answers(version.receipt.thread_id, {sent: bare}, "")
    took_inbox.took(checkout, world.SLUG, picked_bare, fake)
    noted = fake.owner_reply(version.receipt.thread_id, NOTE)
    key = f"{version.id}/1"

    with pytest.raises(Refusal) as refused:
        took_typed.took(
            checkout, world.SLUG, Typed(question=key, words=mockup_end.RIGHT), fake
        )
    left = world.ask_of(checkout).questions[0]
    took_inbox.took(checkout, world.SLUG, noted, fake)

    assert refused.value.code == "inbox-answer-first"
    assert f"--inbox {noted}" in refused.value.fix
    assert (left.state, left.answer) == ("open", None)
    answer = world.ask_of(checkout).questions[0].answer
    assert answer is not None
    assert (answer.picked, answer.note) == ((mockup_end.CHANGE,), NOTE)
