"""The board's words for a decision of the experts (`criteria/says.py`, `criteria/story.py`):
they count the answers on record, as the pull request's row does (`pr_decisions.who`), and a
decision of the release before, with no answers on record, keeps the experts it names."""

from datetime import UTC, datetime

from msgspec.structs import replace

from lem.board.views.criteria import says, story
from lem.records.decisions import Answered, Taken

OPTIONS = ("A: a line of its own", "B: inside the total")
CHOSE = OPTIONS[0]
TWO = Taken(
    id=1,
    at=datetime(2026, 12, 2, 10, 0, tzinfo=UTC),
    what="Where the refund line goes",
    chose=CHOSE,
    why="it reads first",
    by="experts",
    options=OPTIONS,
    advisers=("fable", "astra"),
)
CLAUDE = Answered(family="claude", pick=CHOSE)
CODEX = Answered(family="codex", pick=CHOSE)


def picked(decision: Taken) -> tuple[tuple[str, ...], ...]:
    """The names each option of the decision marks as its pickers."""
    return tuple(option.picked for option in story.options_of(decision))


def test_two_experts_named_and_two_answers_say_both_and_mark_both() -> None:
    both = replace(TWO, answered=(CLAUDE, CODEX))
    how, who = says.how_who(both)
    assert how == "taken by the experts, as both picked it, because it reads first"
    assert who == "by the experts"
    assert picked(both) == (("Fable", "Astra"), ())


def test_two_experts_named_and_one_answer_say_one_and_mark_nobody() -> None:
    one = replace(TWO, answered=(CLAUDE,))
    how, _ = says.how_who(one)
    assert how == (
        "taken by the experts, as the one expert that answered picked it; the other gave no "
        "answer on record, because it reads first"
    )
    assert picked(one) == ((), ())


def test_a_decision_of_the_release_before_with_no_answers_keeps_its_words() -> None:
    how, _ = says.how_who(TWO)
    assert how == "taken by the experts, as both picked it, because it reads first"
    assert picked(TWO) == (("Fable", "Astra"), ())
    alone = replace(TWO, advisers=("fable",))
    assert says.how_who(alone)[0] == (
        "taken by the experts, as the one expert picked it, because it reads first"
    )
    assert picked(alone) == (("Fable",), ())
