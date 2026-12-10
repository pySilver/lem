"""The first line of a task names no command: it says that the owner's own words correct the read,
here in the task's own session and with the task's name in another; on the fast track with him,
it says that its one question comes before the builder
(`docs/plans/2026-12-10-fewer-commands-first-packet-asks.md`, criteria 4 and 6, task 3)."""

import pytest
from msgspec.structs import replace

from fakes.records import MOMENT, record
from lem.model.decisions import marks
from lem.model.task import first_line, first_steps
from lem.records.decisions import Taken
from lem.records.task import Shape

SLUG = "gift-note-in-export"
WORDS = "the export keeps the gift notes in their order"
HERE = "Wrong read? Say so here."
NAMED = f"Wrong read? Say so, and name {SLUG}."


def said(then: str, *, autonomous: bool, named: str | None, **fields: object) -> str:
    """The first line of a task read on the path `then`, with or without the owner, with the
    task's fields `fields` over the defaults."""
    track = "small" if then == "fast" else "full"
    shape = Shape(type="feat", why="his words", track=track)
    task = record(
        SLUG,
        ask=WORDS,
        status="shaping",
        shape=replace(shape, then=then),
        autonomous=autonomous,
        mode="alone" if autonomous else "with-owner",
        **fields,
    ).task
    line = first_line.line_of(task, first_line.Read())
    assert line is not None
    return first_line.composed(line, named)


@pytest.mark.parametrize("then", ["fast", "interview", "lead"])
@pytest.mark.parametrize("autonomous", [False, True], ids=["with-him", "without-him"])
def test_the_first_line_names_no_command_and_says_his_words_correct_it(
    then: str, *, autonomous: bool
) -> None:
    own = said(then, autonomous=autonomous, named=None)
    other = said(then, autonomous=autonomous, named=SLUG)
    assert own.endswith(HERE), own
    assert other.endswith(NAMED), other
    for line in (own, other):
        assert "/lem" not in line, line
        assert "be-careful" not in line, line
        assert "standard-track" not in line, line


def test_the_fast_line_with_the_owner_says_that_its_one_question_comes_before_the_builder() -> (
    None
):
    own = said("fast", autonomous=False, named=None)
    assert own.endswith(
        f"{first_steps.FAST_STEPS} One question to you comes before the builder starts: go, "
        f"the standard track, or careful. {HERE}"
    ), own
    assert "Nothing waits for you." not in own
    # an autonomous task asks nothing and keeps its own words
    alone = said("fast", autonomous=True, named=None)
    assert "question" not in alone, alone


@pytest.mark.parametrize(
    "fields",
    [
        {"owner_careful": MOMENT},
        {
            "decisions": (
                Taken(
                    id=1,
                    at=MOMENT,
                    what=marks.CAREFUL,
                    chose="not careful",
                    why="y",
                    by="owner",
                ),
            )
        },
    ],
    ids=["his-careful-word", "his-answer"],
)
def test_the_fast_line_asks_nothing_once_the_record_holds_his_answer(
    fields: dict[str, object],
) -> None:
    line = said("fast", autonomous=False, named=None, **fields)
    assert line.endswith(f"Nothing waits for you. {HERE}"), line
