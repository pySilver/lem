"""The first line of a task names no command: it says that the owner's own words correct the read,
here in the task's own session and with the task's name in another
(`docs/plans/2026-12-10-fewer-commands-first-packet-asks.md`, criterion 6 and task 3)."""

import pytest
from msgspec.structs import replace

from fakes.records import record
from lem.model.task import first_line
from lem.records.task import Shape

SLUG = "gift-note-in-export"
WORDS = "the export keeps the gift notes in their order"
HERE = "Wrong read? Say so here."
NAMED = f"Wrong read? Say so, and name {SLUG}."


def said(then: str, *, autonomous: bool, named: str | None) -> str:
    """The first line of a task read on the path `then`, with or without the owner."""
    track = "small" if then == "fast" else "full"
    shape = Shape(type="feat", why="his words", track=track)
    task = record(
        SLUG,
        ask=WORDS,
        status="shaping",
        shape=replace(shape, then=then),
        autonomous=autonomous,
        mode="alone" if autonomous else "with-owner",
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
