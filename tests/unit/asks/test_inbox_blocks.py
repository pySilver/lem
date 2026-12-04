"""How Lem and the owner's Inbox each read the question blocks of an ask, for criterion 1 of
`docs/plans/2026-12-04-ask-answers-never-lost.md`, task 1: a block the Inbox ends or opens on
other lines than Lem is a fault that names the line, and an ask of today's form has none. The
commands that refuse such an ask are held in `test_fenced_end.py`, which shares its texts.

The walk of the Inbox is `walkTopLevelLines` of Plannotator 0.29.18, read at its commit
`8c711002b` on 2026-12-04."""

import pytest

from lem.model.asks import checks, inbox_walk, reading
from unit.asks import world
from unit.asks.test_fenced_end import FENCED, FENCED_END, FIXED, SAYS_THE_RULE

# Lem's own end of the block that the Inbox ends at the fenced `:::`.
LEM_END = 18
# A `:::note` with no `:::` of its own, which runs over the question after it.
NOTE = world.LINE_ASK.replace(
    "# The empty cell\n", "# The empty cell\n\n:::note\nThe cell stays empty today.\n"
)
# Display math that closes inside its line, and a block named after it.
MATH = world.LINE_ASK.replace(
    "# The empty cell\n", "# The empty cell\n\n$$x$$ :::note\n"
)
NOTE_AFTER_MATH = "line 3 (:::note)"


def faults(text: str) -> tuple[str, ...]:
    return checks.faults(reading.read(text, "ask.md"))


def test_a_fenced_end_inside_a_question_block_is_a_fault_that_names_its_line() -> None:
    (fault,) = faults(FENCED)
    assert (
        f"the Inbox ends block 1 (Which export form?) at the `:::` of line {FENCED_END}, "
        f"where Lem ends it at line {LEM_END}"
    ) in fault
    assert SAYS_THE_RULE in fault
    assert FENCED.split("\n")[FENCED_END - 1].strip() == ":::"
    assert faults(FIXED) == ()


def test_the_inbox_ends_a_block_at_a_fenced_end_and_passes_a_fence_only_outside_a_block() -> (
    None
):
    question, fence = inbox_walk.parts(FENCED)
    assert (question.kind, question.first, question.last) == ("question", 3, FENCED_END)
    # The fence's closing backticks open a fence for the Inbox, which runs to the end.
    assert (fence.kind, fence.first, fence.closed) == ("fence", FENCED_END + 1, False)
    (block,) = reading.read(FENCED, "ask.md").blocks
    assert (block.first, block.last) == (3, LEM_END)


@pytest.mark.parametrize(
    ("text", "said"),
    [
        pytest.param(
            NOTE,
            "the Inbox reads line 6, where Lem opens block 1 (Keep the empty cell for a "
            "missing note?), inside a block that line 3 (:::note) opens and that runs to "
            "line 13",
            id="a-note-with-no-end-before-a-question",
        ),
        pytest.param(
            MATH,
            "the Inbox reads line 5, where Lem opens block 1 (Keep the empty cell for a "
            f"missing note?), inside a block that {NOTE_AFTER_MATH} opens and that runs to "
            "line 12",
            id="a-note-after-display-math",
        ),
    ],
)
def test_a_block_that_runs_over_the_question_is_a_fault_that_names_its_line(
    text: str, said: str
) -> None:
    (fault,) = faults(text)
    assert said in fault, fault


def test_the_text_after_a_math_close_is_read_again_as_a_line_of_its_own() -> None:
    math, note = inbox_walk.parts(MATH)
    assert (math.kind, math.first, math.last) == ("math", 3, 3)
    assert (note.kind, note.first, note.head) == ("note", 3, ":::note")
    plain = inbox_walk.parts("$$x$$ words\n\n:::question\nWhich?\n:::\n")
    assert [(one.kind, one.first, one.last) for one in plain] == [
        ("math", 1, 1),
        ("question", 3, 5),
    ]


@pytest.mark.parametrize(
    "text",
    [
        pytest.param(world.LINE_ASK, id="a-line"),
        pytest.param(world.INTERVIEW_ASK, id="three-blocks-one-with-a-chart"),
        pytest.param(world.TWO_ASK, id="a-page-of-two"),
        pytest.param(FIXED, id="a-fenced-sample-with-no-end-line"),
        pytest.param(
            world.LINE_ASK.replace(
                "# The empty cell\n",
                "# The empty cell\n\n:::note\nThe cell stays empty today.\n:::\n\n"
                "```markdown\n:::question\nAn example?\n:::\n```\n",
            ),
            id="a-closed-note-and-a-sample-outside-the-block",
        ),
        pytest.param(
            world.LINE_ASK.replace("\n", "\r\n"), id="lines-that-end-with-crlf"
        ),
    ],
)
def test_an_ask_of_todays_form_has_no_fault(text: str) -> None:
    assert faults(text) == ()
