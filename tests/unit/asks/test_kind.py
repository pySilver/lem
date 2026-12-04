"""The kind of an ask, told from the parts of its file (criterion 3, the kind rule): a line is one
block of a bare `Yes` and `No` with the session's guess, or one `:::question-text`, with nothing
that draws; every other file is a page."""

import pytest

from lem.model.asks import kind, reading
from unit.asks import world

TEXT = "# A name\n\n:::question-text\nWhat should the export be called?\n:::\n"


def kind_of(text: str) -> str:
    return kind.kind_of(reading.read(text, "ask.md"))


@pytest.mark.parametrize(
    "text",
    [
        pytest.param(world.LINE_ASK, id="a bare yes or no"),
        pytest.param(
            world.LINE_ASK.replace("- [ ] Yes\n- [ ] No\n", "- [ ] No\n- [ ] Yes\n"),
            id="a bare no or yes",
        ),
        pytest.param(TEXT, id="one question in words"),
        pytest.param(
            world.LINE_ASK.replace(
                "# The empty cell\n", "# The empty cell\n\nThe export of 2026-12-04.\n"
            ),
            id="words above the block",
        ),
        pytest.param(
            world.LINE_ASK + "\n```text\nnote,date\n```\n",
            id="a fence that does not draw",
        ),
    ],
)
def test_a_line_is_one_bare_yes_or_no_or_one_question_in_words(text: str) -> None:
    assert kind_of(text) == "line"


@pytest.mark.parametrize(
    "text",
    [
        pytest.param(world.INTERVIEW_ASK, id="three questions"),
        pytest.param(world.LINE_ASK + "\n" + TEXT.split("\n", 2)[2], id="two blocks"),
        pytest.param(
            world.LINE_ASK.replace("- [ ] Yes", "- [ ] Yes — the cell stays empty"),
            id="a yes with what it causes",
        ),
        pytest.param(
            world.LINE_ASK.replace("- [ ] Yes", "- [ ] Yes\n  the cell stays empty"),
            id="a yes with a line under it",
        ),
        pytest.param(
            world.LINE_ASK.replace("- [ ] No\n", "- [ ] No\n- [ ] Later\n"),
            id="a third option",
        ),
        pytest.param(
            world.LINE_ASK.replace(
                "- [ ] Yes\n- [ ] No", "- [ ] Keep\n- [ ] Drop"
            ).replace("Recommended: Yes", "Recommended: Keep"),
            id="two options that are not yes and no",
        ),
        pytest.param(
            world.LINE_ASK.replace(":::question\n", ":::question-multi\n"),
            id="a yes and a no of several picks",
        ),
        pytest.param(world.LINE_ASK + "\n![The cell](cell.png)\n", id="a picture"),
        pytest.param(
            world.LINE_ASK + '\n<img src="cell.png">\n', id="a picture by its tag"
        ),
        pytest.param(
            world.LINE_ASK + '\n```mermaid\nflowchart LR\n  A["a"] --> B["b"]\n```\n',
            id="a chart",
        ),
        pytest.param(
            TEXT + "\n| note | date |\n| --- | --- |\n| a | b |\n", id="a table"
        ),
    ],
)
def test_every_other_ask_is_a_page(text: str) -> None:
    assert kind_of(text) == "page"
