"""Lem's question after the owner's No on a change of a criterion that his help on a safety stop
made carries the explainer page of the change's ask when that ask was a page
(`app/asks/change_follow.py:drafted_of`, criterion 8 of
`docs/plans/2026-12-09-second-look-opens-with-what-changed.md`): the question is written in the
write of his answer, where no session makes a page, so it takes the change's explainer and its
line under its title."""

from datetime import UTC, datetime
from typing import TYPE_CHECKING

from fakes.records import record
from lem.app.asks.change_follow import drafted_of
from lem.model.asks import explaining
from lem.model.task import explainers
from lem.records.asks import Answer, Ask, Question
from lem.records.decisions import CriterionChanged
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

SLUG = "report-dates"
EARLY = datetime(2026, 1, 1, 9, 0, tzinfo=UTC)
EXPLAINER = "change-1.html"
CHART = '```mermaid\nflowchart TD\n  A["A date"] --> B["The report"]\n```'
WAS = f"A report keeps its dates whole.\n\n{CHART}"
NOW = f"A report keeps each date whole.\n\n{CHART}"
PROMPT = "Before: the old criterion 2. After: the new one. Yes or No?"
CHANGE_ASK = f"# The change of criterion 2 of {SLUG}\n\n:::question\n{PROMPT}\n\n- [ ] Yes\n- [ ] No\n:::\n"


def change_ask(state: Path) -> tuple[Ask, str]:
    """The change's ask of his help on safety stop 1, a page with its explainer, stored in the
    task's folder as Lem stores it, with the explainer's line under its title; and that line."""
    ask_id = "q1-20260101T090000Z"
    folder = places.task_folder(state, SLUG)
    page = folder / explainers.relative(EXPLAINER)
    line = explaining.line_of(EXPLAINER, str(page), None)
    ask = Ask(
        id=ask_id,
        kind="page",
        path=f"ask/{ask_id}/question.md",
        digest="",
        title=f"The change of criterion 2 of {SLUG}",
        thread=SLUG,
        idempotency_key=f"lem-{SLUG}-{ask_id}",
        asked=EARLY,
        questions=(
            Question(
                number=1,
                block="question",
                prompt=PROMPT,
                options=("Yes", "No"),
                key="q-1",
            ),
        ),
        change=3,
        explainer=EXPLAINER,
    )
    stored = folder / ask.path
    stored.parent.mkdir(parents=True)
    stored.write_text(explaining.under_title(CHANGE_ASK, line), encoding="utf-8")
    return ask, line


def test_criterion_8_his_no_on_a_change_asked_on_a_page_is_followed_by_a_question_with_its_explainer(
    tmp_path: Path,
) -> None:
    state = tmp_path / "state"
    before, line = change_ask(state)
    changed = CriterionChanged(
        id=3,
        at=EARLY,
        how="changed",
        criterion=2,
        why="the owner's help on safety stop 1",
        approval=1,
        was=WAS,
        now=NOW,
        decision=2,
    )
    no = Answer(words="No", picked=("No",), source="typed", at=EARLY)
    task = record(SLUG, status="building", asks=(before,), decisions=(changed,))
    ask, text = drafted_of(state, task, before, (changed, 2, no))
    assert ask.explainer == EXPLAINER
    assert ask.change == changed.id
    assert text.split("\n")[:3] == [
        f"# What criterion 2 of {SLUG} should say",
        "",
        line,
    ]
    assert (
        ":::question-text\nCriterion 2 says again: A report keeps its dates whole"
        in text
    )
