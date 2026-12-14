"""The end of a version's ask is read by its own rule (`model/asks/mockup_end.py`; criterion 5 of
`docs/plans/2026-12-14-clickable-mockup-before-the-yes.md`): his notes on the version with no
pick read as "Change it" with those notes, on the page and in an Inbox reply alike, and never as
"It is right"; a pick of "It is right" is that answer, with his notes beside it; and "Change it"
with no note is no answer, so the question still waits.

The ask is the version's of the Update task, `mockup-1.html`, with its one question and its three
options; the page's feedback holds only his note on the confirm, "name the version", as
Plannotator exports a review with no part of answers."""

import msgspec

from lem.model.asks import mockup_end, page_end, page_read, picked
from lem.records.asks import Ask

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
