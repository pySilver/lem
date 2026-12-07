"""The line above the criteria that says why a task's request is not the owner's own sentence
(task `criteria-page-says-why-not-his`): the reason of `mode.not_his` with the request's source
the record holds, the backlog item by its path or the ticket by its id, and no line for a
request that is his own. The fast track's one criterion, a line, holds it inside its question too
(decision 32 of the task decision-pages-put-the-decision-first)."""

from datetime import date
from typing import TYPE_CHECKING

import pytest

from fakes.plannotator import FakePlannotator
from lem.app.asks import criteria_put
from lem.records.criteria import Criteria
from lem.records.tickets import Ticket
from unit.asks import world
from unit.criteria.world import FULL, SMALL

if TYPE_CHECKING:
    from pathlib import Path

ITEM = "docs/backlog/x.md"
SOMEONE = "someone else wrote its request"
NOT_HIS = "This task is not the owner's own request:"


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    return world.workspace(tmp_path / "shop")


@pytest.fixture
def fake() -> FakePlannotator:
    return FakePlannotator(session=world.SESSION)


def line_of(
    checkout: Path,
    fake: FakePlannotator,
    item: str | None = None,
    ticket: Ticket | None = None,
    night: date | None = None,
    text: str = FULL,
) -> str:
    """The line that says why, of the criteria's ask of a request somebody else wrote, with the
    backlog item `item`, the ticket `ticket` and the night `night` on record, put in his Inbox;
    it stands above the criteria."""
    world.inbox_criteria_task(
        checkout,
        text,
        criteria=Criteria(),
        backlog_item=item,
        ticket=ticket,
        night=night,
    )
    criteria_put.put(checkout, world.SLUG, world.SESSION, fake)
    ((_, message),) = fake.messages
    body = message.body
    (line,) = [one for one in body.splitlines() if one.startswith(NOT_HIS)]
    assert body.index(line) < body.index("## Acceptance criteria")
    return line


def test_a_request_somebody_else_wrote_names_the_reason_and_its_backlog_item(
    checkout: Path, fake: FakePlannotator
) -> None:
    line = line_of(checkout, fake, item=ITEM)
    assert SOMEONE in line
    assert f"`{ITEM}`" in line


def test_a_github_issue_is_named_by_its_id_and_its_repository(
    checkout: Path, fake: FakePlannotator
) -> None:
    ticket = Ticket(tracker="github", id="#42", repo="owner/repo")
    line = line_of(checkout, fake, ticket=ticket)
    assert SOMEONE in line
    assert "`#42`" in line
    assert "`owner/repo`" in line


def test_a_linear_ticket_is_named_by_its_id(
    checkout: Path, fake: FakePlannotator
) -> None:
    line = line_of(checkout, fake, ticket=Ticket(tracker="linear", id="MBZ-12"))
    assert SOMEONE in line
    assert "`MBZ-12`" in line


def test_a_task_the_night_opened_names_the_night_and_its_backlog_item(
    checkout: Path, fake: FakePlannotator
) -> None:
    line = line_of(checkout, fake, night=date(2026, 12, 7), item=ITEM)
    assert "the night of 2026-12-07 opened it" in line
    assert f"`{ITEM}`" in line


def test_a_record_with_no_item_and_no_ticket_gives_the_reason_alone(
    checkout: Path, fake: FakePlannotator
) -> None:
    assert line_of(checkout, fake) == f"{NOT_HIS} {SOMEONE}."


def test_the_fast_tracks_one_criterion_says_why_inside_its_question(
    checkout: Path, fake: FakePlannotator
) -> None:
    ticket = Ticket(tracker="github", id="#42", repo="owner/repo")
    line = line_of(checkout, fake, ticket=ticket, text=SMALL)
    assert SOMEONE in line
    assert "`#42`" in line
    ask = world.ask_of(checkout)
    assert ask.kind == "line"
    ((_, message),) = fake.messages
    prompt = f"Approve the criteria of {world.SLUG}?"
    assert (
        f":::question\n{prompt}\n\n{line}\n\n- [ ] Yes\n- [ ] No\n:::" in message.body
    )


def test_a_request_of_his_own_has_no_such_line(tmp_path: Path) -> None:
    checkout = world.workspace(tmp_path / "shop")
    world.criteria_task(checkout, FULL, backlog_item=ITEM)
    criteria_put.put(
        checkout, world.SLUG, world.SESSION, FakePlannotator(inbox_runs=False)
    )
    ask = world.ask_of(checkout)
    body = (world.folder_of(checkout) / ask.path).read_text(encoding="utf-8")
    assert "## Acceptance criteria" in body
    assert NOT_HIS not in body
    assert SOMEONE not in body
