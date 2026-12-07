"""The strict read of a page's feedback against that page's own list of keys (criterion 9 of
`docs/plans/2026-12-04-questions-on-plannotator.md`): each answer names a question of the page by
its number and its prompt, and an option it has, or the whole page is unread; his words that name
no option are a fault of words, which keeps only their question open (criterion 2 and decision 6
of `docs/plans/2026-12-04-ask-answers-never-lost.md`)."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.records import MOMENT
from lem.model.asks import answer_lines, feedback, made, page_read, reading, unread
from unit.asks import world

if TYPE_CHECKING:
    from lem.records.asks import Ask

FORM = "Which export form, A or B?"
CELL = "Keep the empty cell? (y/n)"
COLUMNS = """# The columns

:::question-multi
Which columns does the export keep?

- [ ] Date
- [ ] Title
- [ ] Body

Recommended: Date and Title
:::

:::question-text
What does the file name say?
:::
"""


def ask_of(text: str = world.TWO_ASK) -> Ask:
    parsed = reading.read(text, "ask.md")
    return made.made(world.SLUG, 1, parsed, "page", MOMENT)


def read(
    text: str, keys: tuple[str, ...] = ("1", "2"), ask: Ask | None = None
) -> page_read.PageRead:
    return page_read.read_page(text, keys, ask or ask_of())


def test_a_pick_names_its_question_by_its_number_and_prompt_on_the_page() -> None:
    said = read(
        world.feedback(world.answer(1, FORM, "Answer: A (your recommendation)"))
    )
    assert said.faults == ()
    ((pick,),) = (said.picks,)
    assert (pick.number, pick.picked, pick.words, pick.note) == (1, ("A",), "A", None)


def test_the_picked_b_of_a_real_page_reads_as_b() -> None:
    text = f"## Answers to your questions\n\n1 of 1 question answered.\n\n### Q1. {FORM} (line 4)\nAnswer: B\n"
    assert [pick.picked for pick in read(text, ("1",)).picks] == [("B",)]


def test_a_page_opened_again_with_only_the_open_question_binds_its_q1_to_that_question() -> (
    None
):
    said = read(world.feedback(world.answer(1, CELL, "Answer: No")), keys=("2",))
    assert said.faults == ()
    assert [(pick.number, pick.words) for pick in said.picks] == [(2, "No")]


def test_a_question_with_no_answer_and_a_skip_still_wait() -> None:
    text = world.feedback(
        world.answer(1, FORM, "Skipped"),
        "### Unanswered\n- Q2. Keep the empty cell? (y/n) (line 21)\n",
    )
    said = read(text)
    assert (said.picks, said.faults) == ((), ())


def test_a_note_with_no_pick_answers_nothing_and_is_kept_for_the_session() -> None:
    said = read(world.feedback(world.answer(2, CELL, "Note: only for the CSV")))
    assert said.picks == ()
    assert said.notes == (f"{CELL}: only for the CSV",)


def test_a_note_on_the_text_is_kept_for_the_session_with_the_answers() -> None:
    text = world.feedback(
        world.answer(1, FORM, "Answer: A"), notes="## 1. On line 4\n> form\nuse tomlkit"
    )
    said = read(text)
    assert [pick.words for pick in said.picks] == ["A"]
    assert said.notes == ("## 1. On line 4\n> form\nuse tomlkit",)


def test_several_picks_and_words_read_by_their_blocks() -> None:
    ask = ask_of(COLUMNS)
    text = world.feedback(
        world.answer(
            1,
            "Which columns does the export keep?",
            "Answer (your recommendation):",
            "- Date",
            "- Title",
        ),
        world.answer(
            2,
            "What does the file name say?",
            "Answer:",
            "> notes-2026-12",
            "> in order",
            "Note: short",
        ),
    )
    said = read(text, ask=ask)
    assert said.faults == ()
    assert [(pick.picked, pick.words, pick.note) for pick in said.picks] == [
        (("Date", "Title"), "Date, Title", None),
        ((), "notes-2026-12\nin order", "short"),
    ]


def test_the_output_with_no_part_of_answers_is_unread() -> None:
    said = read(
        "# Annotation Feedback\n\nI've reviewed this and have 1 piece of feedback:\n\nlooks fine\n---\n"
    )
    assert said.picks == ()
    assert said.faults == (page_read.NO_PART,)


def test_an_option_the_question_does_not_have_is_unread() -> None:
    said = read(
        world.feedback(
            world.answer(1, FORM, "Answer: C"), world.answer(2, CELL, "Answer: Yes")
        )
    )
    assert said.picks[1:] == ()
    assert said.faults == (
        f"the question {FORM!r}: 'C' is no option of it (its options: A, B)",
    )


@pytest.mark.parametrize(
    ("answered", "fault"),
    [
        pytest.param(
            world.answer(1, CELL, "Answer: Yes"),
            f"Q1 answers {CELL!r}, not {FORM!r}",
            id="the-prompt-of-another-question",
        ),
        pytest.param(
            world.answer(3, CELL, "Answer: Yes"),
            "Q3 is no question of this page",
            id="a-number-past-the-page",
        ),
        pytest.param(
            "### Keep the empty cell? (y/n) (this question is no longer in the document)\nAnswer: Yes\n",
            "an answer to a question the page no longer shows: "
            "'### Keep the empty cell? (y/n) (this question is no longer in the document)'",
            id="a-question-gone",
        ),
    ],
)
def test_a_prompt_that_is_not_that_pages_question_for_its_key_is_unread(
    answered: str, fault: str
) -> None:
    said = read(world.feedback(answered))
    assert said.faults == (fault,)


@pytest.mark.parametrize(
    ("lines", "found"),
    [
        pytest.param(
            ("Answer:", "- A", "- B"),
            "2 picks of a question that takes one",
            id="two-picks",
        ),
        pytest.param(
            ("Answer: A", "maybe B"),
            "a line of no answer's form: 'maybe B'",
            id="a-stray-line",
        ),
    ],
)
def test_an_answer_lem_cannot_read_as_one_leaves_the_page_unread(
    lines: tuple[str, ...], found: str
) -> None:
    said = read(world.feedback(world.answer(1, FORM, *lines)))
    (fault,) = said.faults
    assert found in fault
    assert (said.worded, said.unread_whole()) == ((), True)


@pytest.mark.parametrize(
    ("lines", "found", "typed"),
    [
        pytest.param(
            ("Answer:", "> the second one"),
            "his words 'the second one' name no option of it, and he picked none",
            unread.LABEL,
            id="words-with-no-pick",
        ),
        pytest.param(
            ("Answer: Other: a file per week",),
            "his own words, which name no option: 'a file per week'",
            "a file per week",
            id="other",
        ),
    ],
)
def test_his_words_that_name_no_option_are_a_fault_of_words_that_keeps_the_page_read(
    lines: tuple[str, ...], found: str, typed: str
) -> None:
    said = read(
        world.feedback(
            world.answer(1, FORM, *lines), world.answer(2, CELL, "Answer: Yes")
        )
    )
    assert [pick.number for pick in said.picks] == [2]
    (worded,) = said.worded
    assert (worded.number, worded.typed, worded.reply) == (1, typed, None)
    assert worded.why == f"the question {FORM!r}: {found}"
    assert said.faults == (worded.told(),)
    assert not said.unread_whole()


def test_his_words_and_a_prompt_that_does_not_match_leave_the_whole_page_unread() -> (
    None
):
    said = read(
        world.feedback(
            world.answer(1, FORM, "Answer:", "> the second one"),
            world.answer(2, FORM, "Answer: A"),
        )
    )
    assert len(said.worded) == 1
    assert said.unread_whole()


@pytest.mark.parametrize(
    ("said", "block"),
    [
        pytest.param(answer_lines.Said(skipped=True), "question", id="a-skip"),
        pytest.param(
            answer_lines.Said(note="only for the CSV"), "question", id="a-note"
        ),
        pytest.param(
            answer_lines.Said(text="notes-2026-12"), "question-text", id="words"
        ),
        pytest.param(
            answer_lines.Said(skipped=True, text="later"),
            "question",
            id="a-skip-with-words",
        ),
    ],
)
def test_a_skip_a_note_alone_and_a_question_in_words_read_as_before(
    said: answer_lines.Said, block: str
) -> None:
    ask = ask_of(COLUMNS if block == "question-text" else world.TWO_ASK)
    (question,) = [one for one in ask.questions if one.block == block][:1]
    assert unread.unread_of(question, said, "msg_2") is None


def test_the_line_of_a_fault_of_words_names_the_task_the_question_and_the_reply() -> (
    None
):
    (question, _) = ask_of().questions
    said = answer_lines.Said(text="the second one")
    found = unread.unread_of(question, said, "msg_2")
    assert found is not None
    assert found.told("export", "q1-x").endswith(
        '; the session reads them and takes them with lem ask took export --typed "LABEL" '
        "--question q1-x/1 --reply msg_2"
    )
    assert found.told().endswith("takes them with lem ask took --typed")


def test_his_own_words_outside_the_answers_are_the_rest_and_plannotators_lines_are_not() -> (
    None
):
    reply = (
        "Answered 1 question.\n\nuse tomlkit for this\n\nYou have 1 other question open in this thread. "
        "It stays open; the person will answer it in the Inbox. Don't re-ask it.\n\n"
        "## Answers to your questions\n\n1 of 2 questions answered.\n\n### Q1. A (line 3)\nAnswer: Yes\n"
    )
    assert feedback.parts_of(reply).rest == "use tomlkit for this"
    bare = "Answered 1 question.\n\n## Answers to your questions\n\n1 of 1 question answered.\n\n### Q1. A (line 3)\nAnswer: Yes\n"
    assert feedback.parts_of(bare).rest == ""
    copy = f"{bare}\n# Feedback on the attached files\n\n## criteria.md\n> line 4\ncriterion 2 must also cover empty rows\n"
    assert "criterion 2 must also cover empty rows" in feedback.parts_of(copy).rest


# The ask of a change of the owner's (`model/asks/change_ask.py`): one question, a bare Yes and No.
CHANGED = "Before: A dash. After: An empty cell. Yes or No?"
CHANGE_ASK = f"""# The change of criterion 2 of export-notes-in-order

:::question
{CHANGED}

- [ ] Yes
- [ ] No
:::
"""


def change_ask() -> Ask:
    """The ask of the change number 3 of a criterion, which takes a bare Yes or No."""
    return replace(ask_of(CHANGE_ASK), change=3)


@pytest.mark.parametrize(
    "note",
    [
        pytest.param("No, keep the old text", id="against-the-pick"),
        pytest.param("Yes, fine", id="the-same-as-the-pick"),
    ],
)
def test_criterion_2_a_pick_with_his_words_on_a_change_ask_answers_nothing_and_names_his_pick(
    note: str,
) -> None:
    """Criterion 2 of `docs/plans/2026-12-07-change-ask-five-gaps.md`, steps 1 to 3: the question
    stays open, and the session reads his words beside the pick the fault names."""
    text = world.feedback(world.answer(1, CHANGED, "Answer: Yes", f"Note: {note}"))
    said = read(text, keys=("1",), ask=change_ask())
    assert said.picks == ()
    (worded,) = said.worded
    assert (worded.number, worded.typed) == (1, unread.LABEL)
    assert repr(note) in worded.why
    assert "his pick 'Yes'" in worded.why
    assert said.faults == (worded.told(),)
    assert not said.unread_whole()


def test_criterion_2_a_bare_pick_on_a_change_ask_is_taken() -> None:
    said = read(
        world.feedback(world.answer(1, CHANGED, "Answer: No")),
        keys=("1",),
        ask=change_ask(),
    )
    assert (said.faults, [pick.words for pick in said.picks]) == ((), ["No"])


def test_criterion_2_two_picks_with_his_words_on_a_change_ask_leave_the_whole_page_unread() -> (
    None
):
    """Decision 9 of the task's record: a fault of form comes before his words, so two picks
    of a question that takes one never become words the session may take."""
    text = world.feedback(
        world.answer(1, CHANGED, "Answer:", "- Yes", "- No", "Note: Yes, fine")
    )
    said = read(text, keys=("1",), ask=change_ask())
    (fault,) = said.faults
    assert "2 picks of a question that takes one" in fault
    assert (said.picks, said.worded, said.unread_whole()) == ((), (), True)
