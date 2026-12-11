"""The typed record of a task's plan talk, in the one form the landing and the board read
(`TalkForm` of `main`): a talk that breaks a rule of the talk, and no rule of a count, is
taken. The tester's and the writer's runs are jobs of the span `builder`, which the time card
draws on the builders' lane."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from fakes.records import MOMENT
from lem.app.tasks.spans import marked
from lem.board.views.timeline import shapes, worked
from lem.model.task import talk
from lem.model.task.span_forms import Given
from lem.records.work import Talk
from unit.task import spaces

if TYPE_CHECKING:
    from pathlib import Path

SLUG = "invoice-total"
TALK = Talk(
    reviewer="codex",
    turns=6,
    questions=3,
    settled=2,
    open=1,
    repaired=2,
    design=1,
    unargued=0,
    root=1,
    layer=1,
    shared=1,
    at=MOMENT,
)
NO_QUESTION = replace(
    TALK,
    turns=2,
    questions=0,
    settled=0,
    open=0,
    repaired=0,
    design=0,
    root=0,
    layer=0,
    shared=0,
)


def test_the_tester_and_the_writer_are_jobs_of_the_builders_span(
    tmp_path: Path,
) -> None:
    where = spaces.workspace(tmp_path / "repo")
    spaces.made(where, SLUG, status="building")
    for job in ("the tests", "the docs"):
        marked(where.state, SLUG, Given(name="builder", edge="start", job=job))
    marked(where.state, SLUG, Given(name="builder", edge="end", job="the tests"))
    task = spaces.read(where, SLUG).task
    assert [(span.name, span.job, span.end is None) for span in task.spans] == [
        ("builder", "the tests", False),
        ("builder", "the docs", True),
    ]
    assert [worked.said_of(task, span) for span in task.spans] == [
        (shapes.BUILDERS, "The tests", "the tester"),
        (shapes.BUILDERS, "The docs", "the writer"),
    ]


def test_what_breaks_a_rule_of_the_talk_and_not_a_count_is_taken() -> None:
    # more decisions two questions named than design choices, and more turns than its bound
    over = replace(
        TALK,
        turns=11,
        questions=2,
        settled=1,
        open=1,
        repaired=1,
        design=1,
        unargued=3,
        root=0,
        layer=0,
        shared=0,
    )
    for counts in (
        replace(TALK, shared=2),
        over,
        replace(NO_QUESTION, turns=3, unargued=1),
    ):
        assert talk.refusal(counts) is None
    assert talk.bound(over) == 10
    assert over.turns > talk.bound(over)
