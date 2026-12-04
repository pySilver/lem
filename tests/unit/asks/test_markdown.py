"""The check of an ask's Markdown: each part every ask needs, each refused by its own fault, and
the whole picture a page past the owner's yes needs (task 3 of
`docs/plans/2026-12-04-questions-on-plannotator.md`)."""

import pytest

from lem.kernel.errors import Refusal
from lem.model.asks import checks, reading
from unit.asks import world

GOOD = world.LINE_ASK


def faults(text: str) -> tuple[str, ...]:
    return checks.faults(reading.read(text, "ask.md"))


def test_a_whole_ask_has_no_fault() -> None:
    assert faults(GOOD) == ()
    assert faults(world.INTERVIEW_ASK) == ()


@pytest.mark.parametrize(
    ("text", "fault"),
    [
        pytest.param(
            GOOD.replace("# The empty cell\n", "The empty cell\n"),
            "a first heading of its own",
            id="no heading",
        ),
        pytest.param(
            GOOD.replace("# The empty cell\n", "## The empty cell\n"),
            "a first heading of its own",
            id="a second-level heading first",
        ),
        pytest.param(
            "# The empty cell\n\nKeep it?\n", "a question block", id="no block"
        ),
        pytest.param(
            GOOD.rstrip().removesuffix(":::"), "has no `:::` line", id="not ended"
        ),
        pytest.param(
            GOOD.replace("Keep the empty cell for a missing note?\n", ""),
            "has no question",
            id="no question",
        ),
        pytest.param(GOOD.replace("- [ ] No\n", ""), "has 1 options", id="one option"),
        pytest.param(
            GOOD.replace("- [ ] Yes\n- [ ] No\n", ""), "has 0 options", id="no option"
        ),
        pytest.param(
            GOOD.replace("- [ ] No\n", "- [ ] yes\n"),
            "names one option twice",
            id="an option twice",
        ),
        pytest.param(
            GOOD.replace("Recommended: Yes\n", ""),
            "has 0 `Recommended:` lines",
            id="no guess",
        ),
        pytest.param(
            GOOD.replace("Recommended: Yes\n", "Recommended: Yes\nRecommended: No\n"),
            "has 2 `Recommended:` lines",
            id="two guesses",
        ),
        pytest.param(
            GOOD.replace("Recommended: Yes", "Recommended: Maybe"),
            "`Recommended: Maybe` names no option of it",
            id="a guess of no option",
        ),
        pytest.param(
            world.INTERVIEW_ASK.replace(
                "Recommended: Date and Title", "Recommended: Date and Author"
            ),
            "`Recommended: Date and Author` names no option of it",
            id="a multi guess of no option",
        ),
        pytest.param(
            GOOD.replace("Recommended: Yes", "Recommended: No"),
            "its guess, `Recommended: No`, stands first among its options",
            id="a guess after another option",
        ),
        pytest.param(
            world.INTERVIEW_ASK.replace(
                "Recommended: Date and Title", "Recommended: Date and Body"
            ),
            "its guess, `Recommended: Date and Body`, stands first among its options",
            id="a multi guess after another option",
        ),
    ],
)
def test_each_part_an_ask_lacks_is_its_own_fault(text: str, fault: str) -> None:
    found = faults(text)
    assert any(fault in one for one in found), found


def test_a_question_block_inside_a_code_fence_is_code_and_no_block() -> None:
    text = "# A sample\n\n```markdown\n:::question\nWhich?\n:::\n```\n"
    assert reading.read(text, "ask.md").blocks == ()
    assert "a question block" in faults(text)[0]


def test_a_code_fence_that_never_closes_is_refused() -> None:
    with pytest.raises(Refusal) as refused:
        reading.read(GOOD + "\n```mermaid\nflowchart LR\n", "ask.md")
    assert refused.value.code == "open-fence"


def test_the_guess_of_one_pick_or_of_several_first_has_no_fault() -> None:
    assert faults(GOOD) == ()
    assert faults(world.INTERVIEW_ASK) == ()
    swapped = world.INTERVIEW_ASK.replace(
        "- [ ] Date\n- [ ] Title\n", "- [ ] Title\n- [ ] Date\n"
    )
    assert faults(swapped) == ()


def test_a_question_in_words_needs_no_options_and_no_guess() -> None:
    text = "# A name\n\n:::question-text\nWhat should the export be called?\n:::\n"
    assert faults(text) == ()


def test_the_lines_of_a_block_of_its_own_are_no_question_and_no_option() -> None:
    text = GOOD.replace(
        ":::question\n", ":::question\nReplaces: msg_1/q-1\nStakes: the export\n"
    )
    block = reading.read(text, "ask.md").blocks[0]
    assert block.prompt == "Keep the empty cell for a missing note?"
    assert [choice.label for choice in block.choices] == ["Yes", "No"]
    assert block.own == ("replaces", "stakes", "recommended")


# A page past the owner's yes with the whole picture.
WHOLE = """# The export after the yes

Agreed: the export keeps each note in the order the owner wrote it.

1. The export of 2026-12-04 has a note with no date.
2. Lem cannot tell where it goes.

:::question
Where does a note with no date go?

- [ ] Last — the owner sees it at the end of the file
- [ ] First — the owner sees it at the top of the file

Recommended: Last

Holds up: the export
:::
"""


def picture(text: str) -> tuple[str, ...]:
    return checks.picture_faults(reading.read(text, "ask.md"))


def test_a_page_past_the_yes_with_the_whole_picture_has_no_fault() -> None:
    assert faults(WHOLE) == ()
    assert picture(WHOLE) == ()
    stopped = WHOLE.replace("Holds up: the export", "Stopped: the export cannot start")
    assert picture(stopped) == ()


@pytest.mark.parametrize(
    ("text", "fault"),
    [
        pytest.param(
            WHOLE.replace(
                "Agreed: the export keeps each note in the order the owner wrote it.\n",
                "",
            ),
            "the agreed outcome",
            id="no agreed outcome",
        ),
        pytest.param(
            WHOLE.replace("2. Lem cannot tell where it goes.\n", ""),
            "a numbered case of two steps or more",
            id="a case of one step",
        ),
        pytest.param(
            WHOLE.replace(" — the owner sees it at the end of the file", ""),
            "what the owner would see with each option",
            id="an option with no end",
        ),
        pytest.param(
            WHOLE.replace("Holds up: the export\n", ""),
            "`Holds up: WORK` or `Stopped: WHY`",
            id="nothing waits",
        ),
    ],
)
def test_each_part_of_the_whole_picture_a_page_lacks_is_its_own_fault(
    text: str, fault: str
) -> None:
    found = picture(text)
    assert any(fault in one for one in found), found
