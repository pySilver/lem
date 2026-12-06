"""The criteria's ask and the owner's answer to it (criteria 2, 4 step 5, and 5 of
`docs/plans/2026-12-04-questions-on-plannotator.md`, "The criteria answer").

The note's read, a direction or his No, is the session's judgment: a case gives the session's
reading as the command it runs, and holds what Lem does with it."""

import re
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from fakes.plannotator import FakePlannotator
from lem.app.asks import criteria_put, took_inbox, took_page
from lem.app.asks.took_out import PageEnd
from lem.app.criteria import answer_no, answer_yes, approve, change, typed
from lem.kernel.errors import Refusal
from lem.model.asks import reading
from lem.model.criteria import digest, waits
from lem.ports.plannotator_pages import Annotated, AnnotateEnd, Approved, Dismissed
from lem.ports.plannotator_threads import ThreadAnswer
from unit.asks import world
from unit.criteria.world import FULL, SMALL

if TYPE_CHECKING:
    from lem.records.asks import Ask

# Each ask here goes to the task's Inbox thread: its wait is no talk (`world.inbox_task`, or the
# criteria of a request somebody else wrote under "busy"). A page laid on such an ask by hand
# (`world.opened`) is a record that only Lem 0.4.23 wrote, since `lem ask page` refuses an ask of
# the Inbox now: the cases that open one hold that record on purpose (criterion 8 of
# `docs/plans/2026-12-05-one-question-one-place.md`).

PROMPT = f"Approve the criteria of {world.SLUG}?"
# A line that opens a block of the Inbox: `:::` and a name, at any indent (Plannotator 0.29.17,
# `DIRECTIVE_OPEN_RE`).
OPENS = re.compile(r":::\s*\S+\s*")
SCOPE = "criterion 2 must also cover empty rows"
DIRECTION = "use tomlkit for this"
CHART = [
    "```mermaid",
    "flowchart TD",
    '  A["An export of one month"] --> B{"Has the order a note?"}',
    '  B -->|"yes"| C["The note in its cell"]',
    '  B -->|"no"| D["An empty cell"]',
    "```",
]


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    return world.workspace(tmp_path / "shop")


@pytest.fixture
def fake() -> FakePlannotator:
    return FakePlannotator(session=world.SESSION)


def put(checkout: Path, fake: FakePlannotator) -> Ask:
    criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
    return world.ask_of(checkout)


def asked(checkout: Path, fake: FakePlannotator, text: str = FULL) -> Ask:
    """The criteria wait for his yes, asked as an ask in his Inbox, with its page open at the
    Mac: a record of Lem 0.4.23."""
    world.inbox_criteria_task(checkout, text)
    ask = put(checkout, fake)
    world.opened(checkout, ask)
    return world.ask_of(checkout)


def ended(
    checkout: Path, fake: FakePlannotator, ask: Ask, end: AnnotateEnd
) -> took_page.Took:
    return took_page.took(
        checkout, world.SLUG, PageEnd(ask=ask.id, page=1, end=end), fake
    )


def picked(label: str, note: str | None = None) -> str:
    lines = [f"Answer: {label}", *((f"Note: {note}",) if note else ())]
    return world.feedback(world.answer(1, PROMPT, *lines))


def approvals(checkout: Path) -> tuple[int, ...]:
    return tuple(one.number for one in world.read(checkout).task.criteria.approvals)


def wait_answer(
    checkout: Path, question: str
) -> tuple[str, str | None, str | None] | None:
    found = [one for one in world.read(checkout).task.questions if one.id == question]
    answer = found[0].answer if found else None
    return None if answer is None else (answer.option, answer.note, answer.came)


def inbox_state(fake: FakePlannotator) -> str:
    return fake.states["msg_1/q-1"]


def inbox_yes(
    fake: FakePlannotator, note: str | None = None, label: str = "Yes"
) -> str:
    answer = ThreadAnswer(selected=(label,), note=note)
    return fake.owner_answers("msg_1", {"msg_1/q-1": answer}, "Answered 1 question.")


def test_criteria_of_65_lines_with_a_chart_reach_the_inbox_whole_with_one_question_of_yes_and_no(
    checkout: Path, fake: FakePlannotator
) -> None:
    lines = list(map(str, FULL.rstrip("\n").split("\n")))
    lines.extend(["", *CHART, ""])
    lines.extend(
        f"   The row {number} of the export keeps its gift note."
        for number in range(65 - len(lines))
    )
    text = "\n".join(lines) + "\n"
    assert len(text.splitlines()) == 65
    world.inbox_criteria_task(checkout, text)
    ask = put(checkout, fake)
    ((sent, message),) = fake.messages
    body = message.body
    assert all(line in body.splitlines() for line in text.splitlines())
    assert "```mermaid" in body.splitlines()
    blocks = reading.read(body, "message").blocks
    assert [
        (block.prompt, [one.label for one in block.choices]) for block in blocks
    ] == [(PROMPT, ["Yes", "No"])]
    assert ask.kind == "page"
    raw = (world.folder_of(checkout) / "criteria.md").read_bytes()
    record = world.read(checkout).task
    hold = waits.hold_of(record)
    assert hold is not None
    assert ask.criteria is not None
    assert ask.criteria.shown == digest.shown(raw)
    assert ask.criteria.question == f"criterion:{world.SLUG}:20260101T090000Z"
    (copy,) = message.attachments
    assert Path(copy).read_text(encoding="utf-8") == text
    assert sent.questions[0].prompt == PROMPT


def openers(body: str) -> list[str]:
    """The lines of `body` that open a block of the Inbox: `:::` and a name, at any indent,
    after a byte order mark too (Plannotator 0.29.17, `DIRECTIVE_OPEN_RE`)."""
    trimmed = (line.strip().strip("\ufeff") for line in body.split("\n"))
    return [line for line in trimmed if OPENS.fullmatch(line)]


def test_a_line_of_the_criteria_that_opens_a_block_changes_and_no_other_line_does(
    checkout: Path, fake: FakePlannotator
) -> None:
    case = [
        "## How it works",
        "",
        "An answer of the page reaches the session: the owner sees",
        "",
        "   :::question",
        "   Drop the column?",
        "",
        "   - [ ] Drop the column",
        "   Recommended: yes",
        "   :::",
        ":::note",
        "\t:::question-multi",
        "\ufeff:::question",
        "Stopped: yes",
    ]
    text = FULL + "\n" + "\n".join(case) + "\n"
    world.inbox_criteria_task(checkout, text)
    put(checkout, fake)
    ((_, message),) = fake.messages
    body = message.body.split("\n")
    escaped = [
        "   \\:::question",
        "   \\:::",
        "\\:::note",
        "\t\\:::question-multi",
        "\ufeff\\:::question",
    ]
    assert all(line in body for line in escaped)
    assert all(line.replace("\\", "") not in body for line in escaped)
    for kept in ("   - [ ] Drop the column", "   Recommended: yes", "Stopped: yes"):
        assert kept in body
    assert openers(message.body) == [":::question"]
    assert PROMPT in body


def test_the_copy_of_the_criteria_is_attached_line_for_line_with_its_block_lines_changed(
    checkout: Path, fake: FakePlannotator
) -> None:
    works = ["", "## How it works", "", "  :::question", "The export reads each note."]
    lines = ["", *FULL.rstrip("\n").split("\n"), *works]
    at = lines.index("  :::question")
    text = "\n".join(lines) + "\n"
    world.inbox_criteria_task(checkout, text)
    put(checkout, fake)
    ((_, message),) = fake.messages
    (copy,) = message.attachments
    copied = Path(copy).read_text(encoding="utf-8").split("\n")
    sheet = text.split("\n")
    assert len(copied) == len(sheet)
    assert copied[at] == "  \\:::question"
    assert copied[:at] == sheet[:at]
    assert copied[at + 1 :] == sheet[at + 1 :]
    assert copied[0] == ""
    assert openers("\n".join(copied)) == []


def test_approve_with_no_notes_approves_the_criteria_and_withdraws_the_inbox_question(
    checkout: Path, fake: FakePlannotator
) -> None:
    ask = asked(checkout, fake)
    took = ended(checkout, fake, ask, Approved())
    assert took.criteria is not None
    assert (took.criteria.reading, took.criteria.recorded, took.criteria.approval) == (
        "yes",
        True,
        1,
    )
    assert approvals(checkout) == (1,)
    assert ask.criteria is not None
    assert wait_answer(checkout, ask.criteria.question) == ("yes", None, "page")
    assert inbox_state(fake) == "superseded"
    assert [one.state for one in world.ask_of(checkout).questions] == ["answered"]


@pytest.mark.parametrize(
    "end",
    [
        pytest.param(Approved(feedback=world.feedback(notes=SCOPE)), id="approve"),
        pytest.param(
            Annotated(feedback=world.feedback(notes=SCOPE)), id="send-feedback"
        ),
        pytest.param(Approved(feedback=picked("Yes", SCOPE)), id="yes-with-the-note"),
    ],
)
def test_a_note_that_names_a_criterion_approves_nothing_and_its_no_is_recorded_by_the_session(
    checkout: Path, fake: FakePlannotator, end: Approved | Annotated
) -> None:
    ask = asked(checkout, fake)
    took = ended(checkout, fake, ask, end)
    assert took.criteria is not None
    assert (took.criteria.reading, took.criteria.recorded) == ("note", False)
    assert [note.words for note in took.notes] == [SCOPE]
    assert approvals(checkout) == ()
    assert inbox_state(fake) == "open"
    assert ask.criteria is not None
    given = (ask.criteria.question, "page")
    answer_no.taken(checkout, world.SLUG, SCOPE, given, fake)
    assert wait_answer(checkout, ask.criteria.question) == ("no", SCOPE, "page")
    assert inbox_state(fake) == "superseded"


def test_approve_with_a_note_that_only_gives_a_direction_is_his_yes_by_the_sessions_read(
    checkout: Path, fake: FakePlannotator
) -> None:
    ask = asked(checkout, fake)
    took = ended(
        checkout, fake, ask, Approved(feedback=world.feedback(notes=DIRECTION))
    )
    assert took.criteria is not None
    assert took.criteria.reading == "note"
    assert approvals(checkout) == ()
    assert ask.criteria is not None
    asked_yes = approve.Asked(by="owner", shown=ask.criteria.shown)
    said = answer_yes.taken(
        checkout, world.SLUG, asked_yes, (ask.criteria.question, "page"), fake
    )
    assert (said.recorded, said.approval) == (True, 1)
    assert approvals(checkout) == (1,)


@pytest.mark.parametrize(
    ("end", "said", "pressed"),
    [
        pytest.param(
            Annotated(feedback=picked("No", DIRECTION)),
            ("No", False),
            "the owner picked No;",
            id="no-sent-as-feedback",
        ),
        pytest.param(
            Approved(feedback=picked("No", DIRECTION)),
            ("No", True),
            "the owner picked No, and pressed Approve;",
            id="no-and-approve",
        ),
        pytest.param(
            Approved(feedback=picked("Yes", DIRECTION)),
            ("Yes", True),
            "the owner picked Yes, and pressed Approve;",
            id="yes-and-approve",
        ),
    ],
)
def test_a_note_on_the_page_comes_to_the_session_with_his_pick_and_his_approve(
    checkout: Path,
    fake: FakePlannotator,
    end: Approved | Annotated,
    said: tuple[str, bool],
    pressed: str,
) -> None:
    ask = asked(checkout, fake)
    took = ended(checkout, fake, ask, end)
    assert took.criteria is not None
    assert took.criteria.reading == "note"
    assert (took.criteria.pick, took.criteria.approved) == said
    assert took.criteria.say.startswith(pressed)
    assert approvals(checkout) == ()


def test_a_closed_page_approves_nothing_and_the_criteria_still_wait_in_the_inbox(
    checkout: Path, fake: FakePlannotator
) -> None:
    ask = asked(checkout, fake)
    took = ended(checkout, fake, ask, Dismissed())
    assert took.criteria is None
    assert approvals(checkout) == ()
    assert inbox_state(fake) == "open"
    assert [one.state for one in world.ask_of(checkout).questions] == ["open"]


def test_yes_in_the_inbox_with_no_note_approves_and_the_page_stops(
    checkout: Path, fake: FakePlannotator
) -> None:
    ask = asked(checkout, fake)
    took = took_inbox.took(checkout, world.SLUG, inbox_yes(fake), fake)
    assert took.criteria is not None
    assert (took.criteria.reading, took.criteria.approval) == ("yes", 1)
    assert ask.criteria is not None
    assert wait_answer(checkout, ask.criteria.question) == ("yes", None, "inbox")
    assert [page.pid for page in fake.stopped] == [world.PAGE_PID + 1]


def test_yes_in_the_inbox_with_a_note_waits_for_the_sessions_read(
    checkout: Path, fake: FakePlannotator
) -> None:
    asked(checkout, fake)
    took = took_inbox.took(checkout, world.SLUG, inbox_yes(fake, DIRECTION), fake)
    assert took.criteria is not None
    assert took.criteria.reading == "note"
    assert [note.words for note in took.notes] == [DIRECTION]
    assert approvals(checkout) == ()


def test_a_note_on_the_attached_copy_with_no_pick_leaves_the_question_open(
    checkout: Path, fake: FakePlannotator
) -> None:
    asked(checkout, fake)
    body = f"# Feedback on the attached files\n\n## criteria.md\n\n> 2. An order with no gift note\n{DIRECTION}\n"
    reply = fake.owner_reply("msg_1", body)
    took = took_inbox.took(checkout, world.SLUG, reply, fake)
    assert took.criteria is not None
    assert (took.criteria.reading, took.criteria.recorded) == ("note", False)
    assert "the criteria still wait for his Yes" in took.criteria.say
    assert [note.reply for note in took.notes] == [reply]
    assert approvals(checkout) == ()
    assert inbox_state(fake) == "open"
    assert [one.state for one in world.ask_of(checkout).questions] == ["open"]


def test_a_scope_note_in_one_reply_is_read_before_a_yes_in_a_later_one_can_approve(
    checkout: Path, fake: FakePlannotator
) -> None:
    asked(checkout, fake)
    first = fake.owner_reply("msg_1", SCOPE)
    second = inbox_yes(fake)
    took = took_inbox.took(checkout, world.SLUG, second, fake)
    assert took.criteria is not None
    assert took.criteria.reading == "note"
    assert [(note.reply, note.words) for note in took.notes] == [(first, SCOPE)]
    assert approvals(checkout) == ()


def test_no_with_no_note_is_recorded_as_his_no_with_no_note(
    checkout: Path, fake: FakePlannotator
) -> None:
    ask = asked(checkout, fake)
    took = took_inbox.took(checkout, world.SLUG, inbox_yes(fake, label="No"), fake)
    assert took.criteria is not None
    assert (took.criteria.reading, took.criteria.recorded) == ("no", True)
    assert ":::question-text" in took.criteria.say
    assert ask.criteria is not None
    assert wait_answer(checkout, ask.criteria.question) == (
        "no",
        "No, with no note",
        "inbox",
    )
    assert approvals(checkout) == ()


def test_an_explicit_no_with_a_direction_is_his_no_and_the_same_text_waits_again(
    checkout: Path, fake: FakePlannotator
) -> None:
    ask = asked(checkout, fake)
    took = took_inbox.took(
        checkout, world.SLUG, inbox_yes(fake, DIRECTION, label="No"), fake
    )
    assert took.criteria is not None
    assert took.criteria.reading == "note"
    assert (took.criteria.pick, took.criteria.approved) == ("No", False)
    assert took.criteria.say.startswith("the owner picked No;")
    assert ask.criteria is not None
    answer_no.taken(
        checkout, world.SLUG, DIRECTION, (ask.criteria.question, "inbox"), fake
    )
    again = typed.unchanged(checkout, world.SLUG)
    assert again.question != ask.criteria.question
    assert approvals(checkout) == ()


def test_after_the_criteria_changed_a_yes_to_the_old_text_records_nothing_and_says_so(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake)
    assert ask.criteria is not None
    answer_no.taken(checkout, world.SLUG, SCOPE, (ask.criteria.question, "typed"), fake)
    changed = tmp_path / "changed.md"
    changed.write_text(
        FULL.replace(
            'not the word "None".', 'not the word "None", also for an empty row.'
        )
    )
    change.changed(checkout, world.SLUG, changed, SCOPE)
    with pytest.raises(Refusal) as caught:
        ended(checkout, fake, ask, Approved())
    assert caught.value.code == "older-text"
    assert "answered 'No' in the terminal" in caught.value.why
    assert approvals(checkout) == ()


def test_two_yes_answers_to_the_same_text_record_one_approval(
    checkout: Path, fake: FakePlannotator
) -> None:
    ask = asked(checkout, fake)
    assert ask.criteria is not None
    asked_yes = approve.Asked(by="owner", shown=ask.criteria.shown)
    given = (ask.criteria.question, "typed")
    first = answer_yes.taken(checkout, world.SLUG, asked_yes, given, fake)
    second = answer_yes.taken(
        checkout, world.SLUG, asked_yes, (ask.criteria.question, "inbox"), fake
    )
    assert (first.recorded, second.recorded) == (True, False)
    assert approvals(checkout) == (1,)
    assert second.came == "in the terminal"
    assert second.approval is None


def test_a_second_yes_names_the_approval_that_ended_its_wait_when_the_record_names_it(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    ask = asked(checkout, fake)
    assert ask.criteria is not None
    answer_no.taken(
        checkout, world.SLUG, DIRECTION, (ask.criteria.question, "typed"), fake
    )
    again = typed.unchanged(checkout, world.SLUG)
    asked_yes = approve.Asked(by="owner", shown=again.shown)
    first = answer_yes.taken(
        checkout, world.SLUG, asked_yes, (again.question, "page"), fake
    )
    second = answer_yes.taken(
        checkout, world.SLUG, asked_yes, (again.question, "page"), fake
    )
    assert (first.approval, second.approval, second.recorded) == (1, 1, False)


def test_the_fast_tracks_one_criterion_is_a_line_and_its_yes_approves_it(
    checkout: Path, fake: FakePlannotator
) -> None:
    world.inbox_criteria_task(checkout, SMALL)
    ask = put(checkout, fake)
    assert ask.kind == "line"
    assert ask.criteria is not None
    asked_yes = approve.Asked(by="owner", shown=ask.criteria.shown)
    said = answer_yes.taken(
        checkout, world.SLUG, asked_yes, (ask.criteria.question, "typed"), fake
    )
    assert said.recorded
    assert [one.size for one in world.read(checkout).task.criteria.approvals] == [
        "small"
    ]


def test_the_fast_tracks_no_with_no_words_records_nothing_and_asks_what_it_should_say(
    checkout: Path, fake: FakePlannotator
) -> None:
    world.inbox_criteria_task(checkout, SMALL)
    ask = put(checkout, fake)
    took = took_inbox.took(checkout, world.SLUG, inbox_yes(fake, label="No"), fake)
    assert took.criteria is not None
    assert (took.criteria.reading, took.criteria.recorded) == ("no", False)
    assert "what the criterion should say" in took.criteria.say
    assert ask.criteria is not None
    assert wait_answer(checkout, ask.criteria.question) is None


def test_the_criteria_asked_again_withdraw_the_older_ask(
    checkout: Path, fake: FakePlannotator
) -> None:
    world.inbox_criteria_task(checkout, SMALL)
    first = put(checkout, fake)
    (world.folder_of(checkout) / "criteria.md").write_text(
        SMALL.replace("receive", "receives")
    )
    second = put(checkout, fake)
    assert second.id != first.id
    assert [one.state for one in world.ask_of(checkout, index=0).questions] == [
        "withdrawn"
    ]
    assert inbox_state(fake) == "superseded"
