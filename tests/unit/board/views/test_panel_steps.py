"""The step of a card of the task's session (`main`'s `board_task.card_step` and `not_now`): the
card's own page to read, and the step that says why there is nothing to read now."""

import dataclasses
from typing import TYPE_CHECKING

import msgspec

from fixtures.board.moments import ago
from lem.board.views import owed
from lem.board.views.panel import card
from lem.board.views.panel.opened import Opened
from lem.board.views.panel.panel import panel
from lem.records.questions import Answer
from unit.board.views.afternoon import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.inputs.task.steps import NotNow
    from lem.board.views.world import World

ROUNDING = "refund-rounding"
CARD = "4F9A1C2E-7B3D-4E8F-A1B2-C3D4E5F60718"


def answering(afternoon: World, slug: str, source: str = "board") -> World:
    """The afternoon with the owner's answer to the first question of task `slug`."""
    seen = owed.seen(afternoon, slug)
    task = seen.record.task
    picked = Answer(
        option="b",
        label="B",
        source="board" if source == "board" else "session",
        device="phone",
        at=ago(5),
    )
    first = msgspec.structs.replace(task.questions[0], answer=picked)
    questions = (first, *task.questions[1:])
    record = msgspec.structs.replace(
        seen.record, task=msgspec.structs.replace(task, questions=questions)
    )
    changed = msgspec.structs.replace(seen, record=record)
    tasks = tuple(changed if one is seen else one for one in afternoon.tasks)
    return dataclasses.replace(afternoon, tasks=tasks)


def unsaid(step: NotNow) -> NotNow:
    """STEP with no words: what it is beside what it says."""
    return msgspec.structs.replace(step, said="")


def test_a_card_of_the_tasks_session_opens_its_own_page_in_a_frame(
    tmp_path: Path,
) -> None:
    found = panel(world(tmp_path), ROUNDING, "card", opened=Opened(page=CARD))
    assert found.card is not None
    assert found.card.frame == f"/studio/shop/tasks/{ROUNDING}/cards/{CARD}/"
    assert found.card.title == "Round each line of a refund, or only its total?"
    assert found.card.keep == f"card-{CARD}"
    assert found.card.where == card.WHERE


def test_a_card_that_no_longer_waits_says_what_took_effect(tmp_path: Path) -> None:
    before = world(tmp_path)
    afternoon = answering(before, ROUNDING)
    found = panel(afternoon, ROUNDING, "card", opened=Opened(page=CARD))
    assert found.not_now is not None
    assert found.not_now.id == "card-step"
    assert found.not_now.said == (
        "B was taken on the board at 15:55, from the phone. This card no longer waits "
        "for you."
    )
    # The board that took the answer gets no receipt: the step is the one a session's
    # answer and a card that is gone give, but for its words.
    session = panel(
        answering(before, ROUNDING, source="session"),
        ROUNDING,
        "card",
        opened=Opened(page=CARD),
    )
    assert session.not_now is not None
    assert unsaid(found.not_now) == unsaid(session.not_now)
    gone = panel(afternoon, ROUNDING, "card", opened=Opened(page="no-such-card"))
    assert gone.not_now is not None
    assert gone.not_now.said.startswith("This card no longer waits for you:")
    assert unsaid(gone.not_now) == unsaid(found.not_now)
